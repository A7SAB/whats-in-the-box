import csv
import io
import re

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST, require_safe

from audit.models import AuditEvent
from core.models import SiteSettings
from core.web import apply_errors, attempt, needs, paginate

from . import csv_io, services
from .forms import (
    AdjustForm,
    CategoryForm,
    GroupForm,
    ImportForm,
    ItemForm,
    LocationForm,
    MoveForm,
    stock_formset,
)
from .icons import CATEGORY_ICONS
from .models import COLOURS, Attachment, Category, Group, Item, Location
from .search import find_items, sort_items

# --- Catalogue --------------------------------------------------------------


def _number(value):
    return int(value) if value and value.isascii() and value.isdigit() and len(value) < 10 else None


def _filters(request):
    get = request.GET.get
    place = get("location", "")
    return {
        "text": get("q", "").strip()[:200],
        "category": _number(get("category")), "group": _number(get("group")),
        # A location is either one exact spot (a number) or a whole room.
        "location": _number(place), "room": place[5:85] if place.startswith("room:") else "",
        "stock": get("stock") if get("stock") in {"in", "low", "out"} else "",
        "archived": get("archived") == "1" and request.actor.can("items.delete"),
    }


@require_safe
def catalogue(request):
    filters = _filters(request)
    # “#14” or “box 14” goes straight to that box, for when a label won't scan.
    if shortcut := re.fullmatch(r"(?:#|box\s+|drawer\s+)(\d{1,9})", filters["text"], re.I):
        if Location.objects.filter(pk=shortcut[1]).exists():
            return redirect("place", int(shortcut[1]))
    sort = request.GET.get("sort", "")
    items = sort_items(find_items(**filters), sort, filters["text"]).prefetch_related("stock__location")
    rooms = {}
    for location in Location.objects.active():
        rooms.setdefault(location.room, []).append(location)
    groups = Group.objects.active().filter(category__is_archived=False).select_related("category")
    if filters["category"]:
        groups = groups.filter(category=filters["category"])
    return render(request, "inventory/catalogue.html", {
        "page": paginate(request, items, SiteSettings.load().page_size), "filters": filters, "sort": sort,
        "categories": Category.objects.active(), "groups": groups, "rooms": rooms,
        "location_value": request.GET.get("location", ""),
        "filtered": any(filters.values()), "nav": "catalogue"})


@require_safe
def item_detail(request, pk):
    item = get_object_or_404(Item.objects.with_totals().select_related(
        "group__category", "created_by", "updated_by"), pk=pk)
    files = list(item.attachments.all())
    history = AuditEvent.objects.filter(object_type="item", object_id=item.pk)[:10] \
        if request.actor.can("audit.view") and not request.actor.remembered else []
    return render(request, "inventory/item.html", {
        "item": item, "stock": item.stock.select_related("location"), "history": history, "nav": "catalogue",
        "images": [f for f in files if f.is_image], "documents": [f for f in files if not f.is_image],
        "is_low": item.low_stock_at is not None and item.total <= item.low_stock_at,
        "move_form": MoveForm(item=item, auto_id="move_%s"), "add_form": AdjustForm(item=item, auto_id="add_%s")})


def _item_form(request, item=None):
    may_edit = request.actor.can("items.edit") if item else True
    may_count = request.actor.can("stock.update") if item else True
    form = ItemForm(request.POST or None, instance=item)
    stock = stock_formset(request.POST or None, item) if may_count else None
    if request.method == "POST":
        # Both are checked, so every problem shows at once.
        valid = form.is_valid() & (stock is None or stock.is_valid())
        if valid:
            try:
                if item:
                    values = form.values() if may_edit else {}
                    saved = services.update_item(
                        request.actor, item, stock=stock.rows() if stock is not None else None,
                        expected_version=form.cleaned_data["version"], **values)
                else:
                    saved = services.create_item(request.actor, stock=stock.rows(), **form.values())
            except ValidationError as exc:
                apply_errors(form, exc)
            else:
                messages.success(request, "Item saved." if item else f"Added {saved}.")
                if "another" in request.POST:
                    return redirect("item_new")
                return redirect("item", saved.pk)
    # A bound ModelForm changes its instance; read the name from the database for the heading.
    heading = Item.objects.get(pk=item.pk).name if item else ""
    return render(request, "inventory/item_form.html", {
        "form": form, "stock": stock, "item": item, "heading": heading, "nav": "catalogue",
        "has_locations": Location.objects.active().exists()})


@needs("items.add")
def item_new(request):
    return _item_form(request)


@needs("items.edit")
def item_edit(request, pk):
    return _item_form(request, get_object_or_404(Item.objects.select_related("group__category"), pk=pk))


@needs("stock.update")
@require_POST
def item_adjust(request, pk):
    item = get_object_or_404(Item, pk=pk)
    form = AdjustForm(request.POST, item=item)
    if form.is_valid():
        data = form.cleaned_data
        take = request.POST.get("direction") == "take"
        attempt(request, services.adjust_stock, request.actor, item, data["location"],
                -data["amount"] if take else data["amount"], data["note"],
                success=f"{'Took' if take else 'Added'} {data['amount']} at {data['location']}.")
    else:
        messages.error(request, "Choose a location and enter a whole number above zero.")
    return redirect("item", pk)


@needs("stock.update")
@require_POST
def item_move(request, pk):
    item = get_object_or_404(Item, pk=pk)
    form = MoveForm(request.POST, item=item)
    if form.is_valid():
        data = form.cleaned_data
        attempt(request, services.move_stock, request.actor, item, data["location"], data["target"],
                data["amount"], data["note"], success=f"Moved {data['amount']} to {data['target']}.")
    else:
        messages.error(request, "Choose both locations and enter a whole number above zero.")
    return redirect("item", pk)


@needs("items.delete")
@require_POST
def item_archive(request, pk):
    item = get_object_or_404(Item, pk=pk)
    archive = request.POST.get("archive") == "1"
    attempt(request, services.set_item_archived, request.actor, item, archive,
            success=f"Archived {item}." if archive else f"Restored {item}.")
    return redirect("item", pk)


@needs("items.delete")
def item_delete(request, pk):
    item = get_object_or_404(Item.objects.with_totals(), pk=pk)
    if request.method == "POST":
        name = str(item)
        services.delete_item(request.actor, item)
        messages.success(request, f"Deleted {name}.")
        return redirect("catalogue")
    return render(request, "inventory/item_delete.html", {"item": item, "nav": "catalogue"})


# --- Photos and files -------------------------------------------------------

@needs("items.add", "items.edit")
@require_POST
def attachment_add(request, pk):
    item = get_object_or_404(Item, pk=pk)
    upload = request.FILES.get("file")
    if upload is None:
        messages.error(request, "Choose a file first.")
    else:
        attempt(request, services.add_attachment, request.actor, item, upload, success="File added.")
    return redirect("item", pk)


@needs("items.edit")
@require_POST
def attachment_delete(request, pk):
    attachment = get_object_or_404(Attachment.objects.select_related("item"), pk=pk)
    attempt(request, services.delete_attachment, request.actor, attachment, success="File removed.")
    return redirect("item", attachment.item_id)


@require_safe
def attachment_file(request, pk):
    """Files are served through here, so they need a signed-in session like everything else."""
    attachment = get_object_or_404(Attachment, pk=pk)
    try:
        stream = attachment.file.open("rb")
    except FileNotFoundError as exc:
        raise Http404 from exc
    response = FileResponse(stream, as_attachment=not attachment.is_image, filename=attachment.name,
                            content_type=attachment.content_type)
    response.headers["Content-Security-Policy"] = "default-src 'none'; sandbox"
    response.headers["Cache-Control"] = "private, max-age=3600"
    return response


# --- Import and export ------------------------------------------------------

@needs("inventory.export")
@require_safe
def export(request):
    """Exports whatever the catalogue is currently showing."""
    items = Item.objects.filter(pk__in=find_items(**_filters(request)).values("pk"))
    out = io.StringIO()
    out.write("\ufeff")  # makes Excel read it as UTF-8
    csv_io.export_csv(request.actor, out, items)
    return _csv(out.getvalue(), f"inventory-{timezone.localdate():%Y-%m-%d}.csv")


@needs("inventory.import")
@require_safe
def import_template(request):
    out = io.StringIO()
    out.write("\ufeff")
    writer = csv.writer(out)
    writer.writerow(csv_io.COLUMNS)
    writer.writerow(["Cisco Catalyst 9200", "Switches", "General", "24-port access switch", 2, "pcs",
                     "IT Storage Room", "Shelf A2", "Cisco", "C9200-24T", "", "", 1, ""])
    return _csv(out.getvalue(), "inventory-template.csv")


def _csv(text, name):
    return HttpResponse(text, content_type="text/csv; charset=utf-8",
                        headers={"Content-Disposition": f'attachment; filename="{name}"'})


@needs("inventory.import")
def import_page(request):
    may_create = request.actor.can("catalogue.manage") and request.actor.can("locations.manage")
    form = ImportForm(request.POST or None, request.FILES or None)
    if not may_create:
        del form.fields["create_missing"]
    summary, problems = None, []
    checking = "check" in request.POST
    if request.method == "POST" and form.is_valid():
        try:
            summary = csv_io.import_csv(request.actor, form.cleaned_data["file"], dry_run=checking,
                                        create_missing=form.cleaned_data.get("create_missing", False))
        except ValidationError as exc:
            problems = exc.messages
        else:
            if not checking:
                messages.success(request, f"Imported {summary['rows']} rows: {summary['created']} added, "
                                          f"{summary['updated']} updated, {summary['unchanged']} unchanged.")
                return redirect("catalogue")
    return render(request, "inventory/import.html", {
        "form": form, "summary": summary, "problems": problems, "columns": csv_io.COLUMNS,
        "required": [c for c in csv_io.COLUMNS if c in csv_io.REQUIRED], "nav": "catalogue"})


# --- Categories, groups and locations ---------------------------------------

@needs("catalogue.manage")
@require_safe
def categories(request):
    return render(request, "manage/categories.html", {
        "section": "categories", "categories": Category.objects.prefetch_related("groups").order_by(
            "is_archived", "name")})


def _entry_form(request, model, form_class, pk, template, listing, context=None, initial=None):
    entry = get_object_or_404(model, pk=pk) if pk else None
    form = form_class(request.POST or None, instance=entry, initial=initial)
    heading = str(entry) if entry else ""
    # The service validates and saves, so stop the form from checking the model a second time.
    form._post_clean = lambda: None
    if request.method == "POST" and form.is_valid():
        try:
            saved = services.save_entry(request.actor, model, entry, **form.cleaned_data)
        except ValidationError as exc:
            apply_errors(form, exc)
        else:
            messages.success(request, f"Saved {saved}.")
            return redirect(listing)
    return render(request, template, {"form": form, "entry": entry, "heading": heading, "section": listing,
                                      **(context or {})})


@needs("catalogue.manage")
def category_form(request, pk=None):
    return _entry_form(request, Category, CategoryForm, pk, "manage/category_form.html", "categories",
                       {"icons": CATEGORY_ICONS, "colours": COLOURS})


@needs("catalogue.manage")
def group_form(request, pk=None):
    return _entry_form(request, Group, GroupForm, pk, "manage/group_form.html", "categories",
                       initial={"category": _number(request.GET.get("category"))})


def _natural(text):
    """Sort key that puts Box 9 before Box 10."""
    return [(0, int(part), "") if part.isdecimal() else (1, 0, part) for part in re.split(r"(\d+)", text.lower()) if part]


@needs("locations.manage")
@require_safe
def locations(request):
    rooms = {}
    for location in sorted(
            Location.objects.prefetch_related("stock"), key=lambda s: (s.is_archived, s.room.lower(), _natural(s.spot))):
        location.records = sum(1 for s in location.stock.all() if s.quantity)
        rooms.setdefault(location.room, []).append(location)
    return render(request, "manage/locations.html", {"section": "locations", "rooms": rooms})


@needs("locations.manage")
def location_form(request, pk=None):
    names = Location.objects.order_by("room").values_list("room", flat=True).distinct()
    return _entry_form(request, Location, LocationForm, pk, "manage/location_form.html", "locations",
                       {"room_names": names}, initial={"room": request.GET.get("room", "")[:80]} if not pk else None)


ENTRY_KINDS = {"category": (Category, "categories"), "group": (Group, "categories"),
               "location": (Location, "locations")}


@require_POST
def entry_action(request, kind, pk):
    """Archive, restore or delete a category, group or location."""
    if kind not in ENTRY_KINDS:
        raise Http404
    model, listing = ENTRY_KINDS[kind]
    request.actor.require(services.KINDS[model][0])
    entry = get_object_or_404(model, pk=pk)
    action = request.POST.get("action")
    if action == "delete":
        attempt(request, services.delete_entry, request.actor, entry, success=f"Deleted {entry}.")
    elif action in {"archive", "restore"}:
        attempt(request, services.set_entry_archived, request.actor, entry, action == "archive",
                success=f"{'Archived' if action == 'archive' else 'Restored'} {entry}.")
    return redirect(listing)
