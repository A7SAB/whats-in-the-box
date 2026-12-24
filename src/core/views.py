from django.contrib import messages
from django.contrib.auth.decorators import login_not_required
from django.db import connection, transaction
from django.db.models import Count, Q, Sum
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST, require_safe

from accounts.models import User
from audit.log import diff, record, snapshot
from inventory.models import Category, Item, Stock

from . import backups
from .appearance import DENSITIES, FONTS, MODES, TEXT_SIZES, THEMES
from .forms import AppearanceForm, SettingsForm
from .models import BackupJob, SiteSettings
from .web import attempt, needs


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
    """Categories with their groups, sized for the rack drawing on the dashboard."""
    active = Q(groups__items__is_archived=False)
    categories = list(Category.objects.active().prefetch_related("groups")
                      .annotate(records=Count("groups__items", filter=active, distinct=True)))
    units = {(row["item__group"]): row["n"] for row in
             Stock.objects.filter(item__is_archived=False).values("item__group").annotate(n=Sum("quantity")).order_by()}
    records = {row["group"]: row["n"] for row in
               Item.objects.active().values("group").annotate(n=Count("id")).order_by()}
    largest = max(records.values(), default=1)
    for category in categories:
        category.boxes = [
            {"group": group, "records": records[group.pk], "units": units.get(group.pk, 0),
             "size": max(1, round(records[group.pk] * 10 / largest))}
            for group in category.groups.all() if records.get(group.pk)]
        category.units = sum(box["units"] for box in category.boxes)
    return categories


@require_safe
def dashboard(request):
    items = Item.objects.active()
    low = items.low_stock().select_related("group__category").order_by("total", "name")
    return render(request, "dashboard.html", {
        "record_count": items.count(),
        "unit_count": Stock.objects.filter(item__is_archived=False).aggregate(n=Sum("quantity"))["n"] or 0,
        "location_count": Stock.objects.filter(item__is_archived=False, quantity__gt=0)
                                       .values("location").distinct().count(),
        "shelves": _shelves(),
        "recent": items.with_totals().select_related("group__category").order_by("-created_at", "-id")[:6],
        "unsorted": SiteSettings.load().unsorted_group,
        "unsorted_count": items.filter(group=SiteSettings.load().unsorted_group_id or 0).count()
        if request.actor.can("items.edit") else 0,
        "low": low[:8], "low_count": low.count(),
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

ADMIN_PAGES = [  # capability, url name, icon, label
    ("users.manage", "users", "users", "Users"),
    ("roles.manage", "roles", "shield-check", "Roles"),
    ("catalogue.manage", "categories", "layers", "Categories and groups"),
    ("locations.manage", "locations", "map-pin", "Locations"),
    ("audit.view", "audit", "history", "Audit log"),
    ("backups.manage", "backups", "database-backup", "Backups"),
    ("settings.manage", "settings", "settings", "Settings"),
]


@require_safe
def administration(request):
    for capability, url, _, _ in ADMIN_PAGES:
        if request.actor.can(capability):
            return redirect(url)
    return forbidden(request)


@needs("settings.manage")
def settings_page(request):
    site = SiteSettings.load()
    fields = SettingsForm().fields.keys()
    before = snapshot(site, fields)
    form = SettingsForm(request.POST or None, instance=site)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            site = form.save()
            changes = diff(before, snapshot(site, fields))
            if changes:
                record(request.actor, "settings.updated", site, changes)
        messages.success(request, "Settings saved.")
        return redirect("settings")
    return render(request, "manage/settings.html", {"form": form, "section": "settings"})


@needs("backups.manage")
def backups_page(request):
    if request.method == "POST":
        attempt(request, backups.request_backup, request.actor,
                success="Backup requested. It starts within a few seconds; reload to see it.")
        return redirect("backups")
    return render(request, "manage/backups.html", {
        "section": "backups", "backups": backups.list_backups(), "jobs": BackupJob.objects.all()[:8]})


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
