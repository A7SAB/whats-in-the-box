import json
import uuid

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_not_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import connection, transaction
from django.db.models import Count, Exists, OuterRef, Q, Sum
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_POST, require_safe

from accounts import throttle, twofactor
from accounts.forms import PasswordOnlyForm
from accounts.models import User
from audit.log import diff, record, snapshot
from inventory.attention import collect
from inventory.models import Category, Group, Item, Loan, Product, Stock
from inventory.uploads import clean_logo

from . import archives, backups
from .address import is_ip, known_hosts, main_host, public_url, split_hosts, url_for
from .appearance import DENSITIES, FONTS, MODES, TEXT_SIZES, THEMES
from .forms import AppearanceForm, LogoForm, PassphraseForm, RestoreForm, SettingsForm
from .models import BackupJob, RestoreJob, SiteSettings
from .web import attempt, needs

BOXES = 12  # drawn on one shelf of the dashboard
LABEL = Product.Follow.LABEL

@login_not_required
@require_safe
def healthz(request):
    """For the container health check. Says nothing about the installation."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except Exception:  # whatever went wrong, the answer is the same
        return HttpResponse("unavailable", status=503, content_type="text/plain")
    return HttpResponse("ok", content_type="text/plain")


def _shelves():
    """Categories that have something, with their largest models, sized for the rack drawing on the dashboard."""
    here = Stock.objects.filter(item__is_archived=False, item__owner_name="", quantity__gt=0).order_by()
    rows = here.exclude(item__product__tracking=LABEL).values(
        "item__product", "item__product__category", "item__product__name").annotate(n=Sum("quantity"))
    models = {}
    for row in rows:
        models.setdefault(row["item__product__category"], []).append(
            {"model": row["item__product"], "name": row["item__product__name"], "units": row["n"]})
    # What is only followed by a label shows that label instead of a number.
    words = {}
    for pk, name, category, key, labels in here.filter(item__product__tracking=LABEL).values_list(
            "item__product", "item__product__name", "item__product__category", "item__condition",
            "item__product__conditions").distinct():
        words.setdefault((category, pk, name), []).append(next((c["name"] for c in labels if c["id"] == key), ""))
    for (category, pk, name), labels in words.items():
        models.setdefault(category, []).append({"model": pk, "name": name, "units": 0, "words": " / ".join(sorted(labels))})
    categories = list(Category.objects.active().annotate(records=Count(
        "products", filter=Exists(Item.objects.listed().filter(product=OuterRef("products"))),
        distinct=True)).filter(records__gt=0))
    largest = max((box["units"] for boxes in models.values() for box in boxes), default=1)
    used = dict(Loan.objects.in_use().filter(item__owner_name="", item__is_archived=False).order_by()
                .values_list("item__product__category").annotate(Sum("quantity")))
    for category in categories:
        category.in_use = used.get(category.pk, 0)
        boxes = sorted(models.get(category.pk, []), key=lambda box: (-box["units"], box["name"].lower()))
        category.units = sum(box["units"] for box in boxes)
        category.counts = not boxes or any("words" not in box for box in boxes)
        category.boxes, category.others = boxes[:BOXES], max(0, len(boxes) - BOXES)
        for box in category.boxes:  # by the root, or one pallet of paper would flatten everything else
            box["size"] = max(1, round((box["units"] / largest) ** .5 * 10))
    return categories


@require_safe
def dashboard(request):
    items, models = Item.objects.listed(), Product.objects.listed()
    late = Loan.objects.late().with_people()
    names = request.actor.can("holders.view")
    attention = collect(request.actor)
    unsorted_group = SiteSettings.load().unsorted_group
    return render(request, "dashboard.html", {
        "model_count": models.count(),
        "unit_count": Stock.objects.filter(item__is_archived=False, item__owner_name="")
        .exclude(item__product__tracking=LABEL).aggregate(n=Sum("quantity"))["n"] or 0,
        "location_count": Stock.objects.filter(item__is_archived=False, quantity__gt=0)
                                       .values("location").distinct().count(),
        "shelves": _shelves(),
        "recent": models.order_by("-created_at", "-id")[:6],
        "unsorted": unsorted_group,
        "unsorted_count": items.filter(groups=unsorted_group).count()
        if unsorted_group and request.actor.can("items.edit") else 0,
        "names": names, "late": late[:8] if names else late.filter(holder=request.user)[:8],
        "lent_count": Loan.objects.in_use().count(),
        "attention": [(key, short, len(rows)) for key, _, short, rows in attention],
        "attention_count": sum(len(rows) for _, _, _, rows in attention),
        "groups": Group.objects.active().exclude(pk=unsorted_group.pk if unsorted_group else None)
                               .annotate(records=Count("items", filter=Q(items__is_archived=False)))
                               .filter(records__gt=0)[:12],
    })


# --- Appearance -------------------------------------------------------------

def appearance(request):
    if not SiteSettings.load().allow_personal_appearance:
        raise Http404
    if request.method == "POST":
        if "reset" in request.POST:
            User.objects.filter(pk=request.user.pk).update(theme="", mode="", font="", text_size="", density="")
            messages.success(request, "You're using the branch look again.")
            return redirect("appearance")
        form = AppearanceForm(request.POST, instance=request.user)
        if form.is_valid():
            request.user.save(update_fields=form.fields.keys())
            messages.success(request, "Look saved.")
        else:
            messages.error(request, "That choice isn't available. Pick one from the list.")
        return redirect("appearance")
    return render(request, "appearance.html", {
        "themes": THEMES, "fonts": FONTS, "modes": MODES, "text_sizes": TEXT_SIZES, "densities": DENSITIES})


@require_POST
def switch_mode(request):
    """The light/dark button in the top bar."""
    if SiteSettings.load().allow_personal_appearance and request.POST.get("mode") in {"light", "dark"}:
        User.objects.filter(pk=request.user.pk).update(mode=request.POST["mode"])
    target = request.POST.get("next", "")
    safe = url_has_allowed_host_and_scheme(target, {request.get_host()}, require_https=request.is_secure())
    return redirect(target if safe else "dashboard")


# --- Administration ---------------------------------------------------------

ADMIN_PAGES = [  # capability, or several of which one is enough, url name, icon, label
    ("users.manage", "users", "users", "Users"),
    ("roles.manage", "roles", "shield-check", "Roles"),
    (("catalogue.manage", "templates.manage"), "categories", "layers", "Categories and templates"),
    ("catalogue.manage", "groups", "tag", "Groups"),
    ("locations.manage", "locations", "map-pin", "Locations"),
    ("catalogue.manage", "packs", "blocks", "Packs"),
    ("audit.view", "audit", "history", "Audit log"),
    ("backups.manage", "backups", "database-backup", "Backups"),
    ("settings.manage", "settings", "settings", "Settings"),
]


@require_safe
def administration(request):
    pages = admin_pages(request.actor.can)
    return redirect(pages[0]["url"]) if pages else forbidden(request)


def admin_pages(can):
    return [{"url": url, "icon": icon, "label": label} for needed, url, icon, label in ADMIN_PAGES
            if any(can(one) for one in ([needed] if isinstance(needed, str) else needed))]


def _change_logo(site, logo_form):
    """Returns the audit entry for a changed logo, if any."""
    upload, remove = logo_form.cleaned_data["logo"], logo_form.cleaned_data["remove_logo"]
    if not upload and not (remove and site.logo):
        return {}
    old, had = site.logo.name, bool(site.logo)
    if upload:
        site.logo.save("logo", clean_logo(upload), save=False)
    else:
        site.logo = ""
    site.save(update_fields=["logo"])
    if old:
        transaction.on_commit(lambda: site.logo.storage.delete(old))
    return {"logo": ["own" if had else "standard", "own" if upload else "standard"]}


@login_not_required
@require_safe
def logo(request):
    """The site's own logo. Public, because the sign-in page shows it."""
    site = SiteSettings.load()
    if not site.logo:
        raise Http404
    try:
        stream = site.logo.open("rb")
    except FileNotFoundError as exc:
        raise Http404 from exc
    response = FileResponse(stream, content_type="image/png")
    response.headers["Cache-Control"] = "public, max-age=2592000"
    return response


@needs("settings.manage")
def settings_page(request):
    site = SiteSettings.load()
    fields = SettingsForm().fields.keys()
    before = snapshot(site, fields)
    old_host = main_host()
    form = SettingsForm(request.POST or None, instance=site)
    logo_form = LogoForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid() & logo_form.is_valid():
        try:
            with transaction.atomic():
                site = form.save()
                _keep_old_address(site, old_host)
                changes = {**diff(before, snapshot(site, fields)), **_change_logo(site, logo_form)}
                if changes:
                    record(request.actor, "settings.updated", site, changes)
        except ValidationError as exc:
            logo_form.add_error("logo", exc)
        else:
            messages.success(request, "Settings saved." if main_host() == old_host else (
                f"Settings saved. Now open {url_for(main_host())} to check it. This address keeps working too."))
            return redirect("settings")
    return render(request, "manage/settings.html", {
        "form": form, "logo_form": logo_form, "section": "settings", "version": settings.APP_VERSION,
        "main_url": public_url(), "fixed_host": settings.SITE_HOST, "ip_address": is_ip(main_host())})


def _keep_old_address(site, old_host):
    """Labels with the old address are still stuck on the shelves."""
    now, others = site.address or settings.SITE_HOST, split_hosts(site.other_addresses)
    if old_host not in (now, settings.SITE_HOST, *others):
        others.append(old_host)
    site.other_addresses = ", ".join(host for host in others if host not in (now, settings.SITE_HOST))
    site.save(update_fields=["other_addresses"])


@login_not_required
@require_safe
def address_ok(request):
    """The proxy asks this before it makes a certificate for a name."""
    return HttpResponse(status=200 if request.GET.get("domain", "").lower() in known_hosts() else 404)


@needs("backups.manage")
def backups_page(request):
    if request.method == "POST":
        attempt(request, backups.request_backup, request.actor,
                success="Backup requested. It starts within a few seconds; reload to see it.")
        return redirect("backups")
    return render(request, "manage/backups.html", {
        "section": "backups", "backups": backups.list_backups(), "jobs": BackupJob.objects.all()[:8],
        "restores": RestoreJob.objects.exclude(status="checked").defer("payload")[:5],
        "full_control": _full_control(request), "passphrase_form": PassphraseForm(), "restore_form": RestoreForm()})


def _full_control(request):
    return all(request.actor.can(c) for c in ("backups.manage", "settings.manage", "users.manage", "roles.manage"))


def _stamp():
    return f"{timezone.localtime():%Y%m%d-%H%M%S}"


@needs("backups.manage")
@require_POST
def inventory_backup(request):
    """Part A: the whole inventory, readable and restorable."""
    path = archives.export_inventory(request.actor)
    stream = path.open("rb")
    path.unlink()  # the open file stays readable until it has been sent
    return FileResponse(stream, as_attachment=True, filename=f"inventory-only-{_stamp()}.zip",
                        content_type="application/zip")


@needs("backups.manage")
@require_POST
@sensitive_post_parameters()
def config_backup(request):
    """Part B: users, roles and settings, encrypted."""
    form = PassphraseForm(request.POST)
    if not form.is_valid():
        messages.error(request, " ".join(m for errors in form.errors.values() for m in errors))
        return redirect("backups")
    data = archives.export_config(request.actor, form.cleaned_data["passphrase"])
    return HttpResponse(data, content_type="application/octet-stream", headers={
        "Content-Disposition": f'attachment; filename="server-{_stamp()}.config"'})


def _park(upload, suffix):
    """Keep an uploaded file where the scheduler can also reach it."""
    path = archives.incoming() / f"{uuid.uuid4().hex}.{suffix}"
    with path.open("wb") as target:
        for chunk in upload.chunks():
            target.write(chunk)
    return path


@needs("backups.manage")
@require_POST
@sensitive_post_parameters("passphrase")
def restore_upload(request):
    """Check an uploaded backup from start to finish. Nothing changes yet."""
    form = RestoreForm(request.POST, request.FILES)
    if not form.is_valid():
        messages.error(request, "Choose a backup file first.")
        return redirect("backups")
    upload, parked = form.cleaned_data["file"], None
    try:
        if upload.size > settings.MAX_RESTORE_MB * 1024 * 1024:
            raise archives.ArchiveError("This file is too large to restore in the browser. Use the command line.")
        head = upload.read(512)
        upload.seek(0)
        if head.startswith(archives.MAGIC):
            if not _full_control(request):
                raise archives.ArchiveError("Only an administrator can restore a configuration.")
            content = archives.read_config(upload.read(), form.cleaned_data["passphrase"])
            job = RestoreJob(kind="config", payload=twofactor.encrypt(json.dumps(content)),
                             summary=archives.describe_config(content),
                             made_at=content["created"])
        elif head[257:262] == b"ustar":
            if not _full_control(request):
                raise archives.ArchiveError("Only an administrator can restore a full backup.")
            parked = _park(upload, "tar")
            found = backups.inspect(parked, archives.incoming(), request.user.username)
            job = RestoreJob(kind="full", upload=parked.name, summary=found["summary"], made_at=found["made"],
                             payload=json.dumps({"name": upload.name, "has_account": found["has_account"]}))
        else:
            parked = _park(upload, "zip")
            manifest, _ = archives.read_inventory(parked)
            job = RestoreJob(kind="inventory", upload=parked.name, summary=archives.describe_inventory(manifest),
                             made_at=manifest["created"])
    except (ValidationError, backups.BackupError) as exc:
        if parked:
            parked.unlink(missing_ok=True)
        messages.error(request, " ".join(exc.messages) if isinstance(exc, ValidationError) else str(exc))
        return redirect("backups")
    job.requested_by = request.user
    job.save()
    return redirect("restore_confirm", job.pk)


@needs("backups.manage")
@sensitive_post_parameters("password")
def restore_confirm(request, pk):
    job = get_object_or_404(RestoreJob.objects.defer("payload"), pk=pk, requested_by=request.user, status="checked")
    if job.kind != "inventory" and not _full_control(request):
        raise PermissionDenied
    form = PasswordOnlyForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        limits = throttle.code_limits(f"password-{request.user.pk}")
        wait, _ = throttle.attempt(limits)
        if wait:
            form.add_error("password", "Too many attempts. Try again in 15 minutes.")
        elif not request.user.check_password(form.cleaned_data["password"]):
            form.add_error("password", "That isn't your password.")
        else:
            throttle.clear_after_success(limits)
            RestoreJob.objects.filter(pk=job.pk, status="checked").update(status="requested")
            record(request.actor, "backup.restore_requested", job, note=job.summary)
            messages.success(request, "Restore started. A full backup is saved first. Reload this page to follow it.")
            return redirect("backups")
    has_account = job.kind != "full" or json.loads(job.payload)["has_account"]
    return render(request, "manage/restore.html", {
        "job": job, "form": form, "section": "backups", "has_account": has_account, "now_count": {
        "items": Item.objects.count(), "users": User.objects.count()}})


@needs("backups.manage")
@require_POST
def backup_download(request, name):
    path = backups.find_backup(name)
    if path is None:
        raise Http404
    record(request.actor, "backup.downloaded", note=name)
    return FileResponse(path.open("rb"), as_attachment=True, filename=name, content_type="application/x-tar")


# --- Errors -----------------------------------------------------------------

def _error(request, status, title, text):
    # request.actor may be missing if the failure happened early.
    return render(request, "error.html", {"title": title, "text": text, "home": reverse("dashboard")}, status=status)


def forbidden(request, exception=None):
    return _error(request, 403, "You don't have access to this",
                  "Your account can't open this page. Ask an administrator if you need it.")


def not_found(request, exception=None):
    return _error(request, 404, "This page doesn't exist",
                  "The item may have been deleted, or the address is incomplete.")


def csrf_failure(request, reason=""):
    return _error(request, 403, "This form has expired",
                  "Go back, reload the page and send the form again.")


@login_not_required
def server_error(request):
    return HttpResponse("<!doctype html><title>Something went wrong</title><h1>Something went wrong</h1>"
                        "<p>The problem has been written to the server log. Try again, and tell an administrator "
                        "if it keeps happening.</p>", status=500)
