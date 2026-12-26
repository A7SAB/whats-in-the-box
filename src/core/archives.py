"""Two partial backups, next to the complete one in core.backups.

* The inventory archive is a .zip with every category, group, location, model,
  piece, loan, picture and file, plus inventory.csv for reading in a spreadsheet.
* The configuration archive holds settings, roles and users. It contains
  password hashes and two-step secrets, so it is always encrypted.

Restoring either replaces that part and leaves the other, and the audit log, alone.
"""
import base64
import hashlib
import io
import json
import os
import re
import tempfile
import uuid
import zipfile
from datetime import datetime
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.contrib.sessions.models import Session
from django.core import serializers
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.management.color import no_style
from django.core.serializers.json import DjangoJSONEncoder
from django.db import connection, transaction
from django.db.migrations.loader import MigrationLoader
from django.utils import timezone

from accounts import twofactor
from accounts.capabilities import ADMINISTRATOR
from accounts.models import Capability, RecoveryCode, Role, User
from audit.log import record
from audit.models import AuditEvent
from inventory import csv_io
from inventory.always_asked import ask_always
from inventory.models import (
    Attachment,
    Attribute,
    Category,
    CategoryField,
    Group,
    Item,
    Loan,
    Location,
    Logo,
    Pack,
    Product,
    ProductAttribute,
    SavedFilter,
    Stock,
    Template,
    Variant,
)
from inventory.own_choices import give_own_choices
from inventory.own_loans import end_own_loans
from inventory.ready_templates import add_ready
from inventory.upgrade_to_1_4 import OLD_ONLY, is_old, upgrade
from inventory.upgrade_to_1_7 import mend_filter
from inventory.upgrade_to_1_7 import upgrade as upgrade_to_1_7

from .models import SiteSettings

INVENTORY, CONFIG = "inventory", "config"
FORMAT = 1
# Parents before children; deleting goes the other way round.
MODELS = [Pack, Logo, Category, CategoryField, Group, Location, Attribute, Template, Product, ProductAttribute, Variant,
          Item, Stock, Attachment, Loan]
STORED_FILE = re.compile(r"attachments/[0-9a-f]{32}\Z")
# An archive names the migrations that its inventory had. Without these it still needs the same steps.
READY_TEMPLATES, EMPTY_TO_TEMPLATES = "0017_ready_templates", "0018_empty_models_to_templates"
ALWAYS_ASKED, OWN_CHOICES = "0019_versions_always_asked", "0020_own_choices"
CONTENT_TYPES = {"image/jpeg", "image/png", "application/pdf"}
INCOMPLETE = "This archive is incomplete, so it can't be brought up to date."
MAX_UNPACKED = 4 * 1024**3
MAGIC = b"WITB-CONFIG-1\n"
MIN_PASSPHRASE = 12
PROFILE = ["username", "email", "full_name", "is_active", "must_change_password", "password", "totp_enabled", "theme",
           "mode", "font", "text_size", "density"]
# Shown for reference when rebuilding a server. None of these is a secret.
# A second branch can start from the same configuration, but not with the same address.
OWN_TO_SERVER = ("id", "unsorted_group", "logo", "address", "other_addresses")
ENVIRONMENT = ["SITE_HOST", "HTTPS_PORT", "TIME_ZONE", "MAX_UPLOAD_MB", "SESSION_ABSOLUTE_HOURS", "HSTS_SECONDS",
               "WEB_WORKERS", "MAIL_HOST"]


class ExactEncoder(DjangoJSONEncoder):
    """Django's own encoder rounds times to milliseconds; a backup shouldn't."""

    def default(self, value):
        return value.isoformat() if isinstance(value, datetime) else super().default(value)


class ArchiveError(ValidationError):
    """Something is wrong with an archive. The message is safe to show."""


def incoming():
    """Working folder shared by the web and scheduler containers."""
    folder = Path(settings.MEDIA_ROOT) / "incoming"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _known_migrations(app):
    return {name for label, name in MigrationLoader(connection).disk_migrations if label == app}


def _manifest(kind, app, **extra):
    return {"kind": kind, "format": FORMAT, "app_version": settings.APP_VERSION, "created": timezone.now().isoformat(),
            "site_name": SiteSettings.load().site_name, "migrations": sorted(_known_migrations(app)), **extra}


def _check_manifest(manifest, kind, app):
    if manifest.get("kind") != kind or manifest.get("format") != FORMAT:
        raise ArchiveError("This file is not the right kind of backup, or it was made by an incompatible version.")
    if set(manifest["migrations"]) - _known_migrations(app):
        raise ArchiveError("This backup comes from a newer version of the application. Update first, then restore.")


# --- Inventory --------------------------------------------------------------

def _user_fields(model):
    return [f.name for f in model._meta.fields if f.related_model is User]


def export_inventory(actor):
    """Write the archive to a temporary file and return its path. The caller deletes it."""
    actor.require("backups.manage")
    handle, name = tempfile.mkstemp(dir=incoming(), suffix=".zip")
    os.close(handle)
    path = Path(name)
    try:
        with transaction.atomic():
            if not connection.savepoint_ids:  # one consistent moment, even while people are working
                with connection.cursor() as cursor:
                    cursor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
            _write_inventory(actor, path)
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    return path


def _pictures():
    return [(owner.image.storage, owner.image.name) for model in (Logo, Category, Product, Template)
            for owner in model.objects.exclude(image="")]


def _write_inventory(actor, path):
    usernames = dict(User.objects.values_list("pk", "username"))
    data, counts = [], {}
    for model in MODELS:
        rows = serializers.serialize("python", model.objects.order_by("pk"))
        for row in rows:
            for field in _user_fields(model):
                row["fields"][field] = usernames.get(row["fields"][field])
        counts[model._meta.model_name] = len(rows)
        data += rows
    files = {}
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        stored = [(a.file.storage, a.file.name) for a in Attachment.objects.all()]
        stored += _pictures()
        for storage, name in stored:
            try:
                with storage.open(name) as stream:
                    content = stream.read()
            except FileNotFoundError:
                continue  # already missing on the server; the check on restore would refuse the archive otherwise
            files[name] = hashlib.sha256(content).hexdigest()
            archive.writestr(f"files/{name}", content, compress_type=zipfile.ZIP_STORED)
        text = io.StringIO()
        text.write("\ufeff")
        csv_io.export_csv(actor, text)
        archive.writestr("inventory.csv", text.getvalue())
        body = json.dumps(data, cls=ExactEncoder, ensure_ascii=False).encode()
        archive.writestr("data.json", body)
        archive.writestr("manifest.json", json.dumps(_manifest(
            INVENTORY, "inventory", counts=counts, files=files, data=hashlib.sha256(body).hexdigest(),
            unsorted_group=SiteSettings.load().unsorted_group_id), indent=1))
    record(actor, "backup.inventory", note=f"{counts['item']} items, {len(files)} files")


def read_inventory(path):
    """Check an archive completely, without changing anything. Returns (manifest, rows)."""
    try:
        with zipfile.ZipFile(path) as archive:
            if sum(info.file_size for info in archive.infolist()) > MAX_UNPACKED:
                raise ArchiveError("This archive is too large.")
            manifest = json.loads(archive.read("manifest.json"))
            _check_manifest(manifest, INVENTORY, "inventory")
            body = archive.read("data.json")
            if hashlib.sha256(body).hexdigest() != manifest["data"]:
                raise ArchiveError("This archive is damaged.")
            rows = json.loads(body)
            for name, digest in manifest["files"].items():
                if not STORED_FILE.match(name):
                    raise ArchiveError("This archive contains an unexpected file.")
                if hashlib.sha256(archive.read(f"files/{name}")).hexdigest() != digest:
                    raise ArchiveError("This archive is damaged: a picture or file doesn't match its checksum.")
    except (zipfile.BadZipFile, KeyError, ValueError, TypeError, OSError) as exc:
        raise ArchiveError("This is not an inventory backup, or it is damaged.") from exc
    allowed = {f"inventory.{model._meta.model_name}" for model in MODELS} | OLD_ONLY
    for row in rows:
        if row.get("model") not in allowed:
            raise ArchiveError("This archive contains unexpected data.")
        if row["model"] == "inventory.attachment" and row["fields"]["content_type"] not in CONTENT_TYPES:
            raise ArchiveError("This archive contains an unexpected kind of file.")
    return manifest, rows


def _many(count, one, more=""):
    return f"{count:,} {one if count == 1 else more or one + 's'}"


def describe_inventory(manifest):
    counts = manifest["counts"]
    return (f"{_many(counts['item'], 'item')} in {_many(counts['category'], 'category', 'categories')} and "
            f"{_many(counts['location'], 'location')}, with "
            f"{_many(len(manifest['files']), 'picture or file', 'pictures and files')}")


def restore_inventory(actor, path):
    """Replace the whole inventory. Numbers stay the same, so printed labels keep working."""
    actor.require("backups.manage")
    actor.require("items.delete")
    manifest, rows = read_inventory(path)
    people = {name.lower(): pk for pk, name in User.objects.values_list("pk", "username")}
    storage = Attachment._meta.get_field("file").storage
    before = {a.file.name for a in Attachment.objects.all()} | {name for _, name in _pictures()}
    notes, more, gone, done = [], [], {}, set(manifest["migrations"])
    if is_old(rows):  # made by version 1.2 or 1.3
        rows, notes = _upgrade(rows)
    if EMPTY_TO_TEMPLATES not in done:  # made before 1.7
        try:
            rows, more, gone = upgrade_to_1_7(rows)
        except (KeyError, TypeError, AttributeError) as exc:
            raise ArchiveError(INCOMPLETE) from exc
    shared = {}
    if OWN_CHOICES not in done:  # the choices were kept with the name of an attribute
        shared = {row["pk"]: row["fields"].pop("choices", []) for row in rows if row["model"] == "inventory.attribute"}
    written = []
    try:
        with zipfile.ZipFile(path) as archive:
            renamed = {}
            for name in manifest["files"]:
                # New names, so that nothing is overwritten until the database has changed over.
                renamed[name] = f"attachments/{uuid.uuid4().hex}"
                storage.save(renamed[name], ContentFile(archive.read(f"files/{name}")))
                written.append(renamed[name])
        with transaction.atomic():
            _replace_rows(rows, people, renamed)
            SiteSettings.objects.update(unsorted_group=Group.objects.filter(pk=manifest.get("unsorted_group")).first())
            _reset_numbering()
            end_own_loans(Loan)  # only an older archive has any
            give_own_choices(ProductAttribute, Variant, Item, shared)
            if ALWAYS_ASKED not in done:
                ask_always(ProductAttribute, Template)
            if READY_TEMPLATES not in done:
                add_ready(Attribute, Template)
            for saved in SavedFilter.objects.filter(query__contains="model=") if gone else []:
                query = mend_filter(saved.query, gone)
                if query != saved.query and len(query) <= 600:
                    SavedFilter.objects.filter(pk=saved.pk).update(query=query)
            record(actor, "backup.inventory_restored", note=describe_inventory(manifest))
            for action, kind, pk, label, changes, text in [*notes, *more]:
                about = {"category": Category, "product": Product, "template": Template}.get(kind)
                record(actor, action, about.objects.get(pk=pk) if about else None, changes,
                       note=text if about else f"{label}: {text}")
    except Exception as exc:
        for name in written:
            storage.delete(name)
        if isinstance(exc, ValidationError):
            raise
        raise ArchiveError(f"The inventory could not be restored, and nothing was changed ({type(exc).__name__}).") from exc
    for name in before:
        storage.delete(name)
    return manifest


def _upgrade(rows):
    """The same step as when the application itself was updated to 1.4."""
    chosen = set(AuditEvent.objects.filter(object_type="category", changes__has_key="serial_numbers")
                 .values_list("object_id", flat=True))
    try:
        return upgrade(rows, {row["pk"] for row in rows if row["model"] == "inventory.category"} - chosen)
    except (KeyError, TypeError, AttributeError) as exc:
        raise ArchiveError(INCOMPLETE) from exc


def _replace_rows(rows, people, renamed):
    SiteSettings.load()  # makes the row on a new server
    SiteSettings.objects.update(unsorted_group=None)
    for model in reversed(MODELS):
        model.objects.all().delete()
    for row in rows:
        fields = row["fields"]
        model = next(m for m in MODELS if row["model"] == f"inventory.{m._meta.model_name}")
        for field in _user_fields(model):
            fields[field] = people.get((fields.get(field) or "").lower())
        for field in ("file", "image"):
            if fields.get(field):
                fields[field] = renamed.get(fields[field], "")
    # Files whose content was already missing when the backup was made are left out.
    ready = [row for row in rows if not (row["model"] == "inventory.attachment" and not row["fields"]["file"])]
    for item in serializers.deserialize("python", ready):
        item.save()  # writes the values as they are, original dates and numbers included


def _reset_numbering():
    """New records must continue after the highest restored number."""
    with connection.cursor() as cursor:
        for statement in connection.ops.sequence_reset_sql(no_style(), MODELS):
            cursor.execute(statement)


# --- Configuration ----------------------------------------------------------

def _key(passphrase, salt):
    key = hashlib.scrypt(passphrase.encode(), salt=salt, n=2**15, r=8, p=1, maxmem=64 * 1024 * 1024, dklen=32)
    return Fernet(base64.urlsafe_b64encode(key))


def _setting_names():
    return [f.name for f in SiteSettings._meta.fields if f.name not in OWN_TO_SERVER]


def export_config(actor, passphrase):
    """The encrypted configuration, as bytes."""
    _require_full_control(actor)
    if len(passphrase) < MIN_PASSPHRASE:
        raise ArchiveError(f"Use a passphrase of at least {MIN_PASSPHRASE} characters.")
    site = SiteSettings.load()
    logo = ""
    if site.logo:
        with site.logo.open("rb") as stream:
            logo = base64.b64encode(stream.read()).decode()
    users = []
    for user in User.objects.select_related("role").prefetch_related("extra_capabilities", "recovery_codes"):
        users.append({
            **{name: getattr(user, name) for name in PROFILE}, "role": user.role.slug,
            "extra": sorted(c.code for c in user.extra_capabilities.all()), "created_at": user.created_at.isoformat(),
            # Stored with this server's own key, so it travels in the clear inside the encrypted file.
            "totp": twofactor.decrypt(user.totp_secret) if user.totp_secret else "",
            "recovery": [c.digest for c in user.recovery_codes.all() if c.used_at is None]})
    content = {
        **_manifest(CONFIG, "accounts"),
        "settings": {name: getattr(site, name) for name in _setting_names()}, "logo": logo,
        "roles": [{"slug": r.slug, "name": r.name, "description": r.description, "is_builtin": r.is_builtin,
                   "capabilities": sorted(r.codes)} for r in Role.objects.all()],
        "users": users, "environment": {name: os.environ.get(name, "") for name in ENVIRONMENT}}
    salt = os.urandom(16)
    record(actor, "backup.config", note=f"{len(users)} users")
    return MAGIC + salt + _key(passphrase, salt).encrypt(json.dumps(content).encode())


def _require_full_control(actor):
    """The configuration decides who may do what, so only an administrator may move it around."""
    for capability in ("backups.manage", "settings.manage", "users.manage", "roles.manage"):
        actor.require(capability)


def read_config(data, passphrase):
    if not data.startswith(MAGIC):
        raise ArchiveError("This is not a configuration backup.")
    salt, token = data[len(MAGIC):len(MAGIC) + 16], data[len(MAGIC) + 16:]
    try:
        content = json.loads(_key(passphrase, salt).decrypt(token))
    except InvalidToken as exc:
        raise ArchiveError("The passphrase is wrong, or the file is damaged.") from exc
    _check_manifest(content, CONFIG, "accounts")
    roles = {role["slug"] for role in content["roles"]}
    if ADMINISTRATOR not in roles or any(user["role"] not in roles for user in content["users"]):
        raise ArchiveError("This configuration backup is incomplete.")
    return content


def describe_config(content):
    active = sum(user["is_active"] for user in content["users"])
    return f"{_many(len(content['users']), 'user')} ({active} active), {_many(len(content['roles']), 'role')} and all settings"


@transaction.atomic
def restore_config(actor, content):
    """Replace settings, roles and users.

    Accounts that aren't in the backup are deactivated, not deleted, because the
    audit log refers to them. The account doing the restore is left exactly as
    it is, so nobody can lock themselves out.
    """
    _require_full_control(actor)
    _check_manifest(content, CONFIG, "accounts")
    roles = {}
    for data in content["roles"]:
        role, _ = Role.objects.update_or_create(slug=data["slug"], defaults={
            "name": f"restoring {data['slug']}"[:60]})
        roles[data["slug"]] = role
    for data in content["roles"]:  # names in a second pass, so that swapped names don't collide
        role = roles[data["slug"]]
        Role.objects.exclude(slug__in=roles).filter(name__iexact=data["name"]).update(name=f"{data['name']} (old)"[:60])
        role.name, role.description = data["name"], data["description"]
        role.save()
        if not role.is_administrator:
            role.capabilities.set(Capability.objects.filter(code__in=data["capabilities"]))

    me = actor.user.pk if actor.user else None
    others = User.objects.exclude(pk=me)
    others.update(email="", is_active=False)
    for data in content["users"]:
        user = User.objects.filter(username__iexact=data["username"]).first()
        if user is not None and user.pk == me:
            continue
        user = user or User()
        for name in PROFILE:
            setattr(user, name, data[name])
        if user.email and User.objects.exclude(pk=user.pk).filter(email__iexact=user.email).exists():
            user.email = ""
        user.role, user.created_at = roles[data["role"]], data["created_at"]
        user.totp_secret, user.totp_last_step = twofactor.encrypt(data["totp"]) if data["totp"] else "", 0
        user.save()
        user.extra_capabilities.set(Capability.objects.filter(code__in=data["extra"]))
        user.recovery_codes.all().delete()
        RecoveryCode.objects.bulk_create([RecoveryCode(user=user, digest=d) for d in data["recovery"]])
        user.devices.all().delete()
    if not User.objects.filter(role__slug=ADMINISTRATOR, is_active=True).exists():
        raise ArchiveError("This backup has no active administrator, so restoring it would lock everyone out.")

    site = SiteSettings.load()
    for name in _setting_names():
        if name in content["settings"]:  # settings added since keep their current value
            setattr(site, name, content["settings"][name])
    old_logo, site.logo = site.logo.name, ""
    if content.get("logo"):
        site.logo.save("logo", ContentFile(base64.b64decode(content["logo"])), save=False)
    site.full_clean()
    site.save()
    if old_logo:
        transaction.on_commit(lambda: site.logo.storage.delete(old_logo))
    # Everyone else signs in again, with the restored accounts.
    for session in Session.objects.iterator():
        if session.get_decoded().get("_auth_user_id") != str(me):
            session.delete()
    record(actor, "backup.config_restored", note=describe_config(content))
