"""Packs: logos for categories, and ready-made lists of categories, groups, models and places.

A pack is a JSON file, or a zip with that file as pack.json and its pictures. wiki/reference/pack-format.md
describes the format. Reading one checks all of it, so what is stored is always usable.
Adding a pack stores it; nothing in the inventory changes until somebody picks what to
take over from it, and that only adds what isn't there yet. Packs hold data, never code.
"""
import io
import json
import re
import unicodedata
import zipfile
import zlib
from functools import cache
from pathlib import Path, PurePosixPath

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db import transaction
from django.utils.text import slugify

from audit.log import record

from . import services
from .icons import CATEGORY_ICONS
from .models import COLOURS, Category, CategoryField, Group, Location, Logo, Need, Pack, Product
from .uploads import clean_category_logo

FORMAT, FORMAT_VERSION = "whats-in-the-box-pack", 1
BUILT_IN = Path(__file__).parent / "ready_packs"
MAX_BYTES = 20 * 1024 * 1024  # of the whole file
MAX_JSON = 2 * 1024 * 1024
MAX_PICTURE = 5 * 1024 * 1024
MAX_PROBLEMS = 30
PICTURES = {".png", ".jpg", ".jpeg", ".webp"}
SLUG = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*\Z")
NEEDS = {"ask": Need.OPTIONAL, "must": Need.REQUIRED, "hide": Need.HIDDEN}
ASKED = {"description": "need_description", "brand": "need_manufacturer", "model_number": "need_model_number",
         "part_number": "need_part_number", "serial_number": "serial_numbers"}
MODEL_FIELDS = {"brand": "manufacturer", "model_number": "model_number", "part_number": "part_number", "unit": "unit",
                "description": "description"}


class PackError(ValidationError):
    """What is wrong with a pack, one line for each problem, with the place in the file."""


# --- Reading ----------------------------------------------------------------

class Checker:
    """Walks through the JSON, returns clean values and collects every problem it meets."""

    def __init__(self):
        self.problems = []

    def wrong(self, where, text):
        if len(self.problems) < MAX_PROBLEMS:
            self.problems.append(f"{where}: {text}")

    def text(self, row, key, where, longest, needed=False, lines=False):
        value = row.get(key, "")
        where = f"{where}.{key}" if where else key
        if not isinstance(value, str):
            self.wrong(where, "must be text in quotes.")
            return ""
        value = unicodedata.normalize("NFC", value).replace("\r\n", "\n").replace("\t", " ").strip()
        if any(unicodedata.category(c) in ("Cc", "Cs") and not (lines and c == "\n") for c in value):
            self.wrong(where, "has a line break or another invisible character in it.")
        elif len(value) > longest:
            self.wrong(where, f"is {len(value)} characters long. The most is {longest}.")
        elif needed and not value:
            self.wrong(where, "must be filled in.")
        return value

    def choice(self, row, key, where, choices, default):
        value = row.get(key, default)
        if not isinstance(value, str) or value not in choices:
            self.wrong(f"{where}.{key}", f"“{str(value)[:40]}” isn't one of: {', '.join(choices)}.")
            return default
        return value

    def rows(self, data, key, where, most, keys):
        """The objects in a list, each with its place in the file."""
        found, place = data.get(key, []), f"{where}.{key}" if where else key
        if not isinstance(found, list):
            self.wrong(place, "must be a list, in [ ].")
            return []
        if len(found) > most:
            self.wrong(place, f"has {len(found)} entries. The most is {most}.")
            return []
        rows = []
        for number, row in enumerate(found, 1):
            if self.is_object(row, f"{place} {number}", keys):
                rows.append((row, f"{place} {number}"))
        return rows

    def is_object(self, row, where, keys):
        if not isinstance(row, dict):
            self.wrong(where, "must be an object, in { }.")
            return False
        for key in row:
            if key not in keys:
                self.wrong(where, f"“{str(key)[:40]}” isn't known here. Use: {', '.join(keys)}.")
        return True

    def once(self, seen, key, where, what):
        key = tuple(part.casefold() for part in key)
        if key in seen:
            self.wrong(where, f"{what} is in the list twice.")
        seen.add(key)


def _length(model, field):
    return model._meta.get_field(field).max_length


def check(data):
    """The clean content of a pack. Raises PackError with everything that is wrong."""
    to = Checker()
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        raise PackError(f"This is not a pack: it must be an object with \"format\": \"{FORMAT}\".")
    if data.get("format_version") != FORMAT_VERSION:
        raise PackError(f"This pack has format_version {str(data.get('format_version'))[:20]}. "
                        f"This version of the application reads {FORMAT_VERSION}.")
    to.is_object(data, "pack", ["format", "format_version", "id", "name", "version", "description", "author", "logos",
                                "categories", "groups", "models", "locations"])
    pack = {"id": to.text(data, "id", "", 60, needed=True), "name": to.text(data, "name", "", 80, needed=True),
            "version": to.text(data, "version", "", 20), "author": to.text(data, "author", "", 80),
            "description": to.text(data, "description", "", 400, lines=True)}
    if pack["id"] and not SLUG.match(pack["id"]):
        to.wrong("id", "can only have small letters, digits and single dashes, such as university-lab.")
    pack["logos"] = _logos(to, data)
    pack["categories"] = _categories(to, data, {row["id"] for row in pack["logos"]})
    pack["groups"] = _groups(to, data)
    pack["models"] = _models(to, data)
    pack["locations"] = _locations(to, data)
    if not to.problems and not any(pack[part] for part in ("logos", "categories", "groups", "models", "locations")):
        to.wrong("pack", "there is nothing in it.")
    if to.problems:
        raise PackError(to.problems)
    return pack


def _logos(to, data):
    found, seen = [], set()
    for row, where in to.rows(data, "logos", "", 300, ["id", "name", "picture"]):
        logo = {"id": to.text(row, "id", where, 60, needed=True), "name": to.text(row, "name", where, 80, needed=True),
                "picture": to.text(row, "picture", where, 200, needed=True)}
        if logo["id"] and not SLUG.match(logo["id"]):
            to.wrong(f"{where}.id", "can only have small letters, digits and single dashes.")
        if PurePosixPath(logo["picture"]).suffix.lower() not in PICTURES:
            to.wrong(f"{where}.picture", "must be a PNG, JPEG or WebP file in the zip.")
        to.once(seen, (logo["id"],), where, f"“{logo['id']}”")
        found.append(logo)
    return found


def _categories(to, data, logos):
    found, seen = [], set()
    keys = ["name", "icon", "logo", "colour", "tracking", "fields", "details"]
    for row, where in to.rows(data, "categories", "", 300, keys):
        category = {
            "name": to.text(row, "name", where, _length(Category, "name"), needed=True),
            "icon": row.get("icon", "package"), "logo": to.text(row, "logo", where, 60),
            "colour": to.choice(row, "colour", where, [key for key, _ in COLOURS], "slate"),
            "tracking": to.choice(row, "tracking", where, Category.Tracking.values, "counted"), "fields": {},
            "details": []}
        if category["icon"] not in CATEGORY_ICONS:
            to.wrong(f"{where}.icon", f"“{str(category['icon'])[:40]}” isn't an icon this application has.")
        if category["logo"] and category["logo"] not in logos:
            to.wrong(f"{where}.logo", f"“{category['logo'][:40]}” isn't the id of one of the logos in this pack.")
        asked = row.get("fields", {})
        if to.is_object(asked, f"{where}.fields", list(ASKED)):
            category["fields"] = {key: to.choice(asked, key, f"{where}.fields", list(NEEDS), "ask")
                                  for key in asked if key in ASKED}
        if category["tracking"] == "counted" and category["fields"].get("serial_number", "hide") != "hide":
            to.wrong(f"{where}.fields.serial_number", "needs “tracking”: “pieces”. Counted things have no serial numbers.")
        labels = set()
        for own, place in to.rows(row, "details", where, 40, ["label", "kind", "required"]):
            detail = {"label": to.text(own, "label", place, _length(CategoryField, "label"), needed=True),
                      "kind": to.choice(own, "kind", place, CategoryField.Kind.values, "text"),
                      "required": own.get("required", False)}
            if not isinstance(detail["required"], bool):
                to.wrong(f"{place}.required", "must be true or false.")
            to.once(labels, (detail["label"],), place, f"“{detail['label']}”")
            category["details"].append(detail)
        to.once(seen, (category["name"],), where, f"“{category['name']}”")
        found.append(category)
    return found


def _groups(to, data):
    found, seen = [], set()
    for row, where in to.rows(data, "groups", "", 300, ["name", "description"]):
        found.append({"name": to.text(row, "name", where, _length(Group, "name"), needed=True),
                      "description": to.text(row, "description", where, _length(Group, "description"))})
        to.once(seen, (found[-1]["name"],), where, f"“{found[-1]['name']}”")
    return found


def _models(to, data):
    found, seen = [], set()
    for row, where in to.rows(data, "models", "", 2000, ["name", "category", *MODEL_FIELDS, "low_stock_at"]):
        model = {"name": to.text(row, "name", where, _length(Product, "name"), needed=True),
                 "category": to.text(row, "category", where, _length(Category, "name"), needed=True)}
        for key, field in MODEL_FIELDS.items():
            model[key] = to.text(row, key, where, _length(Product, field), lines=key == "description")
        model["unit"] = model["unit"] or "pcs"
        if len(model["name"]) == 1:
            to.wrong(f"{where}.name", "must have at least 2 characters.")
        low = model["low_stock_at"] = row.get("low_stock_at")
        if low is not None and (not isinstance(low, int) or isinstance(low, bool) or not 0 <= low <= 1_000_000):
            to.wrong(f"{where}.low_stock_at", "must be a whole number.")
        to.once(seen, [model[key] for key in ("category", "name", "brand", "model_number", "part_number", "unit")], where,
                f"“{model['name']}”")
        found.append(model)
    return found


def _locations(to, data):
    found, seen = [], set()
    for row, where in to.rows(data, "locations", "", 1000, ["room", "cabinet", "spot", "kind"]):
        room, cabinet, spot = Location.tidy(*(to.text(row, key, where, _length(Location, key), needed=key == "room")
                                              for key in ("room", "cabinet", "spot")))
        kind = to.choice(row, "kind", where, Location.Kind.values, "place")
        if kind != "place" and not spot:
            to.wrong(where, f"a {kind} needs a name, in “spot”.")
        found.append({"room": room, "cabinet": cabinet, "spot": spot, "kind": kind})
        to.once(seen, (room, cabinet, spot), where, f"“{', '.join(p for p in (room, cabinet, spot) if p)}”")
    return found


def _only_once(pairs):
    found = dict(pairs)
    if len(found) != len(pairs):
        names = [key for key, _ in pairs]
        raise PackError(f"“{next(n for n in names if names.count(n) > 1)[:40]}” is there twice in one object.")
    return found


def read_json(text):
    """Text to clean content. The place of a typing mistake is part of the message."""
    if len(text) > MAX_JSON:
        raise PackError("This pack is too large.")
    if isinstance(text, bytes):
        try:
            text = text.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise PackError("This is not a text file in UTF-8.") from exc
    try:
        return check(json.loads(text, object_pairs_hook=_only_once))
    except json.JSONDecodeError as exc:
        raise PackError(f"This is not valid JSON. Line {exc.lineno}, character {exc.colno}: {exc.msg}.") from exc
    except (ValueError, RecursionError) as exc:
        raise PackError("This is not valid JSON.") from exc


def read_file(upload):
    """(content, {logo id: cleaned picture}) from an uploaded .json or .zip."""
    if upload.size > MAX_BYTES:
        raise PackError(f"This file is too large. The limit is {MAX_BYTES // 1024 // 1024} MB.")
    data = upload.read()
    if not data.startswith(b"PK"):
        content = read_json(data)
        if content["logos"]:
            raise PackError("The logos in this pack need their pictures. Put pack.json and the pictures in one zip file.")
        return content, {}
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            return _read_zip(archive)
    except (zipfile.BadZipFile, NotImplementedError, RuntimeError, EOFError, OSError, ValueError) as exc:
        raise PackError("This zip file is damaged, or protected with a password.") from exc


def _read_zip(archive):
    """Only files that pack.json mentions are read, each up to a limit. Nothing is unpacked to disk."""
    names = [name for name in archive.namelist() if not name.startswith("__MACOSX/")]
    # Zipping a folder instead of its contents puts everything one level down.
    found = min((n for n in names if n.rsplit("/", 1)[-1] == "pack.json"), key=lambda n: n.count("/"), default=None)
    if found is None:
        raise PackError("There is no pack.json in this zip file.")
    folder = found[:-len("pack.json")]
    content = read_json(_read_member(archive, found, MAX_JSON))
    pictures, problems = {}, []
    for logo in content["logos"]:
        name = folder + logo["picture"].removeprefix("./")
        try:
            if name not in names:
                raise ValidationError("isn't in the zip file.")
            pictures[logo["id"]] = clean_category_logo(_read_member(archive, name, MAX_PICTURE))
            logo["picture"] = f"pictures/{logo['id']}.png"  # what it is from now on
        except ValidationError as exc:
            problems.append(f"{logo['picture']}: {exc.messages[0]}")
    if problems:
        raise PackError(problems[:MAX_PROBLEMS])
    return content, pictures


def _read_member(archive, name, most):
    with archive.open(name) as stream:
        data = stream.read(most + 1)  # what it really is, whatever the zip says about its size
    if len(data) > most:
        raise PackError(f"{name}: is too large. The limit is {most // 1024 // 1024} MB.")
    return data


# --- Keeping ----------------------------------------------------------------

@cache
def built_in():
    """{id: content} of the packs that come with the application."""
    packs = [read_json(path.read_bytes()) for path in sorted(BUILT_IN.glob("*.json"))]
    return {pack["id"]: pack for pack in sorted(packs, key=lambda pack: pack["name"])}


def find(slug):
    """(content, Pack or None for a built-in one), or None."""
    if slug in built_in():
        return built_in()[slug], None
    pack = Pack.objects.filter(slug=slug).prefetch_related("logos").first()
    return (pack.content, pack) if pack else None


@transaction.atomic
def store(actor, content, pictures):
    """Keep a pack, or replace the one with the same id. Categories follow its logos to the new version."""
    actor.require("catalogue.manage")
    if content["id"] in built_in():
        raise PackError(f"id: “{content['id']}” belongs to a pack that comes with the application. Choose another id.")
    pack = Pack.objects.select_for_update().filter(slug=content["id"]).first()
    created = pack is None
    pack = pack or Pack(slug=content["id"], added_by=actor.user)
    pack.name, pack.content = content["name"], content
    pack.full_clean(exclude=["content"])
    pack.save()
    for row in content["logos"]:
        _store_logo(pack, row["id"], row["name"], pictures[row["id"]])
    # A logo that is gone from the new version stays for as long as a category uses it.
    for logo in pack.logos.filter(categories=None).exclude(key__in=[row["id"] for row in content["logos"]]):
        _delete_logo(logo)
    record(actor, "pack.added" if created else "pack.updated", pack, note=f"version {content['version']}"
           if content["version"] else "")
    return pack


def _store_logo(pack, key, name, picture):
    old = pack.logos.filter(key=key).first()
    if old and old.name == name and _bytes(old) == picture.read():
        return
    picture.seek(0)
    if old:
        old.key = f"old-{old.pk}"
        old.save(update_fields=["key"])
    new = Logo(pack=pack, key=key, name=name)
    new.image.save("logo", ContentFile(picture.read()), save=False)
    new.full_clean()
    new.save()
    if old:
        old.categories.update(logo=new)
        _delete_logo(old)


def _bytes(logo):
    try:
        with logo.image.open("rb") as stream:
            return stream.read()
    except FileNotFoundError:
        return b""


def _delete_logo(logo):
    services.delete_files_after_commit([(logo.image.storage, logo.image.name)])
    logo.delete()


def store_pictures(actor, name, uploads):
    """A logo pack from loose pictures. Using the name of an earlier one adds to that."""
    actor.require("catalogue.manage")
    slug = _slug(name, "logos")
    existing = Pack.objects.filter(slug=slug).first()
    content = existing.content if existing else check_empty(slug, name)
    pictures = {logo.key: ContentFile(_bytes(logo)) for logo in existing.logos.all()} if existing else {}
    rows = {row["id"]: row for row in content["logos"] if row["id"] in pictures}
    problems = []
    for upload in uploads:
        title = " ".join(re.sub(r"[_\-]+", " ", PurePosixPath(upload.name).stem).split())[:80] or "Logo"
        key = _slug(title, "logo")
        try:
            if upload.size > MAX_PICTURE:
                raise ValidationError(f"is too large. The limit is {MAX_PICTURE // 1024 // 1024} MB.")
            pictures[key] = clean_category_logo(upload.read())
        except ValidationError as exc:
            problems.append(f"{upload.name}: {exc.messages[0]}")
        rows[key] = {"id": key, "name": title[:1].upper() + title[1:], "picture": f"pictures/{key}.png"}
    if problems:
        raise PackError(problems[:MAX_PROBLEMS])
    data = {"format": FORMAT, "format_version": FORMAT_VERSION, **content, "logos": list(rows.values())}
    return store(actor, check(data), pictures)


def _slug(name, prefix):
    """Names in other scripts have no letters that fit, so they get a number that is always the same."""
    return slugify(name)[:60].strip("-") or f"{prefix}-{zlib.crc32(name.casefold().encode())}"


def check_empty(slug, name):
    return {"id": slug, "name": name.strip(), "version": "", "author": "", "description": "", "logos": [],
            "categories": [], "groups": [], "models": [], "locations": []}


@transaction.atomic
def remove(actor, pack):
    """What was taken over from it stays. Categories with one of its logos go back to their icon."""
    actor.require("catalogue.manage")
    services.delete_files_after_commit([(logo.image.storage, logo.image.name) for logo in pack.logos.all()])
    record(actor, "pack.removed", pack)
    pack.delete()


# --- Taking over ------------------------------------------------------------

def plan(actor, content, pack=None):
    """What the pack has, next to what is here. Each row has a key to pick it by."""
    logos = {logo.key: logo for logo in pack.logos.all()} if pack else {}
    here = {c.name.casefold(): c for c in Category.objects.select_related("logo")}
    known_models = list(Product.objects.all())
    products = {(p.category_id, *_identity(p.name, p.manufacturer, p.model_number, p.part_number, p.unit))
                for p in known_models}
    names = {(p.category_id, p.name.casefold()) for p in known_models}
    numbers = {p.model_number.casefold() for p in known_models if p.model_number}
    groups = {name.casefold() for name in Group.objects.values_list("name", flat=True)}
    places = {tuple(part.casefold() for part in place)
              for place in Location.objects.values_list("room", "cabinet", "spot")}
    known = {row["name"].casefold() for row in content["categories"]} | set(here)
    result = {"categories": [], "groups": [], "models": [], "locations": []}
    for number, row in enumerate(content["categories"]):
        category, logo = here.get(row["name"].casefold()), logos.get(row["logo"])
        # Only for showing: the same object that a saved category would be.
        looks = Category(name=row["name"], icon=row["icon"], colour=row["colour"], logo=logo)
        other_looks = category and (category.icon, category.colour, category.logo_id) != (
            row["icon"], row["colour"], logo.pk if logo else None)
        result["categories"].append({
            "key": f"category-{number}", "looks_key": f"looks-{number}" if other_looks else "", "row": row,
            "looks": looks, "here": category, "note": _category_note(row)})
    for number, row in enumerate(content["groups"]):
        result["groups"].append({"key": f"group-{number}", "row": row, "here": row["name"].casefold() in groups,
                                 "note": row["description"]})
    for number, row in enumerate(content["models"]):
        category = here.get(row["category"].casefold())
        there = category and (category.pk, *_identity(*(row[k] for k in (
            "name", "brand", "model_number", "part_number", "unit")))) in products
        result["models"].append({
            "key": f"model-{number}", "row": row, "here": bool(there),
            # Probably the same thing, typed with more or fewer details. People decide that themselves.
            "similar": not there and bool(category and (category.pk, row["name"].casefold()) in names
                                          or row["model_number"] and row["model_number"].casefold() in numbers),
            "missing": row["category"].casefold() not in known, "note": ", ".join(
                filter(None, [row["brand"], row["model_number"], row["part_number"]]))})
    for number, row in enumerate(content["locations"]):
        path = (row["room"], row["cabinet"], row["spot"])
        result["locations"].append({"key": f"location-{number}", "row": row, "name": ", ".join(filter(None, path)),
                                    "here": tuple(part.casefold() for part in path) in places, "note": ""})
    allowed = {"models": actor.can("items.add"), "locations": actor.can("locations.manage")}
    for part, rows in result.items():
        for entry in rows:
            entry.setdefault("name", entry["row"].get("name"))
            entry["can"] = not entry["here"] and allowed.get(part, True) and not entry.get("missing")
    return result


def _identity(*values):
    return [value.casefold() for value in values]


def _category_note(row):
    parts = ["followed piece by piece" if row["tracking"] == "pieces" else "only counted"]
    if row["details"]:
        parts.append("details: " + ", ".join(own["label"] for own in row["details"]))
    return "; ".join(parts)


def count_new(planned):
    return sum(entry["can"] for rows in planned.values() for entry in rows)


@transaction.atomic
def take_over(actor, content, pack, chosen):
    """Add the chosen rows that aren't here yet. Returns how many of each were added."""
    actor.require("catalogue.manage")
    planned, chosen = plan(actor, content, pack), set(chosen)
    done = {"categories": 0, "groups": 0, "models": 0, "locations": 0, "looks": 0}
    here = {}
    wanted = {e["row"]["category"].casefold() for e in planned["models"] if e["can"] and e["key"] in chosen}
    for entry in planned["categories"]:
        row, looks, name = entry["row"], entry["looks"], entry["row"]["name"].casefold()
        if entry["here"]:
            if entry["looks_key"] and entry["looks_key"] in chosen:
                _save(row["name"], services.save_entry, actor, Category, entry["here"], icon=row["icon"],
                      colour=row["colour"], logo=looks.logo)
                done["looks"] += 1
        elif entry["key"] in chosen or name in wanted:  # a model brings its category along
            here[name] = _save(row["name"], services.save_entry, actor, Category, name=row["name"], icon=row["icon"],
                               colour=row["colour"], logo=looks.logo, tracking=row["tracking"], details=row["details"],
                               **{ASKED[key]: NEEDS[need] for key, need in row["fields"].items()})
            done["categories"] += 1
    for entry in planned["groups"]:
        if entry["can"] and entry["key"] in chosen:
            _save(entry["row"]["name"], services.save_entry, actor, Group, **entry["row"])
            done["groups"] += 1
    for entry in planned["locations"]:
        if entry["can"] and entry["key"] in chosen:
            _save(entry["name"], services.save_entry, actor, Location, **entry["row"])
            done["locations"] += 1
    if wanted:
        here = {c.name.casefold(): c for c in Category.objects.all()}
    for entry in planned["models"]:
        row = entry["row"]
        if entry["can"] and entry["key"] in chosen:
            _save(row["name"], services.create_product, actor, category=here[row["category"].casefold()],
                  name=row["name"], low_stock_at=row["low_stock_at"],
                  **{field: row[key] for key, field in MODEL_FIELDS.items()})
            done["models"] += 1
    if any(done.values()):
        record(actor, "pack.used", pack, {k: [None, n] for k, n in done.items() if n}, note=content["name"])
    return done


def _save(name, function, /, *args, **kwargs):
    """Say which row it was about when something is refused. Then nothing at all is added."""
    try:
        return function(*args, **kwargs)
    except ValidationError as exc:
        raise PackError([f"{name}: {message}" for message in exc.messages]) from exc


# --- Sharing ----------------------------------------------------------------

def make(actor, name, *, groups=False, models=False, locations=False):
    """(file name, bytes) of a pack with this inventory's own lists. No amounts, people or serial numbers."""
    actor.require("catalogue.manage")
    actor.require("inventory.export")
    slug = _slug(name, "lists")
    pictures, pack = {}, check_empty(slug, name)
    if slug in built_in():
        pack["id"] = f"{slug[:55]}-own"
    for category in Category.objects.active().select_related("logo").prefetch_related("fields"):
        source, key = category.image or (category.logo and category.logo.image), ""
        if source:
            key = _slug(category.name, "logo")
            key = key if key not in pictures else f"{key[:45]}-{category.pk}"
            try:
                with source.open("rb") as stream:
                    pictures[key] = clean_category_logo(stream.read()).read()
                pack["logos"].append({"id": key, "name": category.name, "picture": f"pictures/{key}.png"})
            except (FileNotFoundError, ValidationError):
                key = ""
        words = {need: word for word, need in NEEDS.items()}
        pack["categories"].append({
            "name": category.name, "icon": category.icon, "logo": key, "colour": category.colour,
            "tracking": category.tracking,
            "fields": {k: words[getattr(category, field)] for k, field in ASKED.items()},
            "details": [{"label": own.label, "kind": own.kind, "required": own.required} for own in category.fields.all()]})
    if groups:
        pack["groups"] = list(Group.objects.active().values("name", "description"))
    if models:
        for product in Product.objects.current().filter(category__is_archived=False).select_related("category"):
            pack["models"].append({"name": product.name, "category": product.category.name, **{
                key: getattr(product, field) for key, field in MODEL_FIELDS.items()}, "low_stock_at": product.low_stock_at})
    if locations:
        pack["locations"] = list(Location.objects.active().values("room", "cabinet", "spot", "kind"))
    record(actor, "pack.made", note=name)
    return _write(pack, pictures)


def download(content, pack):
    """The file that gives this same pack back when it is added somewhere else."""
    pictures = {logo.key: _bytes(logo) for logo in pack.logos.all()} if pack else {}
    return _write(content, pictures)


def _write(content, pictures):
    lean = {key: value for key, value in content.items() if value not in ("", [])}
    for part in ("categories", "groups", "models", "locations"):
        if part in lean:
            lean[part] = [{k: v for k, v in row.items() if v not in ("", None, {}, [])} for row in lean[part]]
    text = json.dumps({"format": FORMAT, "format_version": FORMAT_VERSION, **lean}, ensure_ascii=False, indent=2) + "\n"
    if not content["logos"]:
        return f"{content['id']}.json", text.encode()
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("pack.json", text)
        for row in content["logos"]:
            archive.writestr(row["picture"], pictures[row["id"]])
    return f"{content['id']}.zip", out.getvalue()
