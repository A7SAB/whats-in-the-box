import csv
import io
import re

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, Prefetch
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST, require_safe

from audit.models import AuditEvent
from core.models import SiteSettings
from core.web import apply_errors, attempt, needs, paginate

from . import csv_io, services
from .forms import (
    NEW,
    AdjustForm,
    CategoryForm,
    GroupForm,
    ImportForm,
    ItemForm,
    LendForm,
    LocationForm,
    MoveForm,
    TypeForm,
    stock_formset,
    type_fields_formset,
)
from .icons import CATEGORY_ICONS
from .models import COLOURS, Attachment, Category, Group, Item, ItemType, Loan, Location
from .search import find_items, sort_items

# --- Catalogue --------------------------------------------------------------


def _number(value):
    return int(value) if value and value.isascii() and value.isdigit() and len(value) < 10 else None


def read_filters(request):
    """The catalogue's filters, from the address or from a form that repeats them."""
    get = (request.POST if request.method == "POST" else request.GET).get
    place = get("location", "")
    return {
        "text": get("q", "").strip()[:200],
        "category": _number(get("category")), "group": _number(get("group")),
        "kind": _number(get("type")),
        # A location is either one exact spot (a number) or a whole room.
        "location": _number(place), "room": place[5:85] if place.startswith("room:") else "",
        "stock": get("stock") if get("stock") in {"in", "low", "out", "lent"} else "",
        "archived": get("archived") == "1" and request.actor.can("items.delete"),
    }


@require_safe
def catalogue(request):
    filters = read_filters(request)
    # “#14” or “box 14” goes straight to that box, for when a label won't scan.
    if shortcut := re.fullmatch(r"(?:#|box\s+|drawer\s+)(\d{1,9})", filters["text"], re.I):
        if Location.objects.filter(pk=shortcut[1]).exists():
            return redirect("place", int(shortcut[1]))
    sort = request.GET.get("sort", "")
    items = sort_items(find_items(**filters), sort, filters["text"]).prefetch_related(
        "stock__location", Prefetch("loans", Loan.objects.open(), to_attr="open_loans"))
    rooms = {}
    for location in Location.objects.active():
        rooms.setdefault(location.room, []).append(location)
    groups = Group.objects.active().filter(category__is_archived=False).select_related("category")
    if filters["category"]:
        groups = groups.filter(category=filters["category"])
    return render(request, "inventory/catalogue.html", {
        "page": paginate(request, items, SiteSettings.load().page_size), "filters": filters, "sort": sort,
        "categories": Category.objects.active(), "types": ItemType.objects.active(), "groups": groups, "rooms": rooms,
        "can_pick": request.actor.can("inventory.export") or request.actor.can("labels.print"),
        "location_value": request.GET.get("location", ""),
        "filtered": any(filters.values()), "nav": "catalogue"})


@require_safe
def item_detail(request, pk):
    item = get_object_or_404(Item.objects.with_totals().select_related(
        "group__category", "type", "created_by", "updated_by"), pk=pk)
    files = list(item.attachments.all())
    history = AuditEvent.objects.filter(object_type="item", object_id=item.pk)[:10] \
        if request.actor.can("audit.view") and not request.actor.remembered else []
    return render(request, "inventory/item.html", {
        "item": item, "stock": item.stock.select_related("location"), "history": history, "nav": "catalogue",
        "images": [f for f in files if f.is_image], "documents": [f for f in files if not f.is_image],
        "is_low": item.low_stock_at is not None and item.total <= item.low_stock_at,
        "move_form": MoveForm(item=item, auto_id="move_%s"), "add_form": AdjustForm(item=item, auto_id="add_%s"),
        "loans": item.loans.open().select_related("source", "lent_by"), "lend_form": LendForm(item=item, auto_id="lend_%s"),
        "borrowers": Loan.objects.order_by("person").values_list("person", flat=True).distinct()[:200]
        if request.actor.can("stock.update") else []})


def _item_form(request, item=None):
    may_edit = request.actor.can("items.edit") if item else True
    may_count = request.actor.can("stock.update") if item else True
    initial, like, place = None, None, None
    if item is None and request.method == "GET":
        like = Item.objects.filter(pk=_number(request.GET.get("like")) or 0).select_related("group").first()
        initial = _starting_point(request, like)
        place = Location.objects.active().filter(pk=_number(request.GET.get("place")) or 0).first()
    form = ItemForm(request.POST or None, request.FILES or None, instance=item, initial=initial, actor=request.actor)
    stock = stock_formset(
        request.POST or None, item, like, place, request.actor.can("locations.manage")) if may_count else None
    if request.method == "POST":
        # Both are checked, so every problem shows at once.
        valid = form.is_valid() & (stock is None or stock.is_valid())
        if valid:
            try:
                saved, count = _save_item(request.actor, form, stock, item, may_edit)
            except ValidationError as exc:
                apply_errors(form, exc)
            else:
                messages.success(request, "Item saved." if item else
                                 f"Added {count} × {saved}, one record for each serial number." if count > 1 else
                                 f"Added {saved}.")
                if "another" in request.POST:
                    return redirect(f"{reverse('item_new')}?like={saved.pk}")
                return redirect("item", saved.pk)
    # A bound ModelForm changes its instance; read the name from the database for the heading.
    heading = Item.objects.get(pk=item.pk).name if item else ""
    return render(request, "inventory/item_form.html", {
        "form": form, "stock": stock, "item": item, "heading": heading, "nav": "catalogue",
        "has_locations": Location.objects.active().exists(),
        "room_names": Location.objects.active().order_by("room").values_list("room", flat=True).distinct()})


def _starting_point(request, like):
    """Start from a similar item (?like=) or a category (?category=)."""
    if like:
        return {**{name: getattr(like, name) for name in ("unit", "manufacturer", "model_number", "part_number",
                                                          "description", "low_stock_at")},
                "name": like.name, "group": like.group_id, "category": str(like.group.category_id), "type": like.type_id}
    start = {"name": request.GET["name"][:160]} if request.GET.get("name") else {}
    category = Category.objects.active().filter(pk=_number(request.GET.get("category")) or 0).first()
    if category:
        start.update({"category": str(category.pk)}, **({"type": category.default_type_id} if category.default_type_id else {}))
    return start or None


def _with_category(actor, form, values):
    """Create the category or group that was asked for in the form."""
    if form.cleaned_data.get("category") == "new" and form.cleaned_data.get("new_category"):
        kind = form.cleaned_data["type"]
        try:
            category = services.save_entry(actor, Category, name=form.cleaned_data["new_category"], default_type=kind,
                                           serial_numbers="required" if kind.one_of_a_kind
                                           else form.cleaned_data.get("new_category_serials") or "hidden",
                                           image=form.cleaned_data.get("new_category_image"))
        except ValidationError as exc:
            raise ValidationError({"new_category": exc.messages}) from exc
        values["group"] = category.groups.get()
    elif values["group"] == NEW:
        category = Category.objects.get(pk=form.cleaned_data["category"])
        name = form.cleaned_data["new_group"]
        try:
            values["group"] = category.groups.active().filter(name__iexact=name).first() or services.save_entry(
                actor, Group, category=category, name=name)
        except ValidationError as exc:
            raise ValidationError({"new_group": exc.messages}) from exc
    return values


@transaction.atomic
def _save_item(actor, form, stock, item, may_edit):
    """All or nothing: a mistake in the item also undoes a category or location made along the way."""
    if item is None:
        return _add_items(actor, form, stock.rows(actor))
    values = _with_category(actor, form, form.values()) if may_edit else {}
    return services.update_item(actor, item, stock=stock.rows(actor) if stock is not None else None,
                                expected_version=form.cleaned_data["version"], **values), 1


@transaction.atomic
def _add_items(actor, form, stock):
    """One item, or one for each serial number. All of them or none."""
    values, serials = _with_category(actor, form, form.values()), form.serials()
    if len(serials) > 1:
        if not Item(group=values["group"], type=values["type"]).one_of_a_kind:
            raise ValidationError({"serial_number": f"In “{values['group'].category}” one record can hold many pieces, "
                                                    "so enter one serial number. To enter one for each piece, set the "
                                                    "category's serial numbers to Required."})
        if len(serials) > 200:
            raise ValidationError({"serial_number": "Enter up to 200 serial numbers at a time."})
        if len(stock) != 1 or stock[0][1] not in (1, len(serials)):
            raise ValidationError(f"You entered {len(serials)} serial numbers, so use one location and the "
                                  f"quantity {len(serials)}.")
        stock = [(stock[0][0], 1)]
    for serial in serials:
        if len(serial) > 120:
            raise ValidationError({"serial_number": "A serial number can have up to 120 characters."})
        item = services.create_item(actor, stock=stock, **{**values, "serial_number": serial})
        if form.cleaned_data.get("photo"):
            form.cleaned_data["photo"].seek(0)
            try:
                services.add_attachment(actor, item, form.cleaned_data["photo"])
            except ValidationError as exc:
                raise ValidationError({"photo": exc.messages}) from exc
    return item, len(serials)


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
def item_lend(request, pk):
    item = get_object_or_404(Item, pk=pk)
    form = LendForm(request.POST, item=item)
    if form.is_valid():
        data = form.cleaned_data
        attempt(request, services.lend, request.actor, item, data["location"], data["amount"], data["person"],
                data["due"], data["note"], success=f"Lent {data['amount']} to {data['person']}.")
    else:
        messages.error(request, "Enter who it is for, how many, and a valid date.")
    return redirect("item", pk)


@needs("stock.update")
@require_POST
def loan_return(request, pk):
    loan = get_object_or_404(Loan.objects.select_related("item", "source"), pk=pk)
    place = Location.objects.active().filter(pk=_number(request.POST.get("location")) or 0).first()
    attempt(request, services.give_back, request.actor, loan, place,
            success=f"Returned to {place or loan.source}.")
    return redirect("loans") if request.POST.get("next") == "loans" else redirect("item", loan.item_id)


@require_safe
def loans(request):
    return render(request, "inventory/loans.html", {
        "loans": Loan.objects.open().select_related("item", "source", "lent_by"), "nav": "loans",
        "returned": Loan.objects.exclude(returned_at=None).select_related("item", "returned_by")
                                .order_by("-returned_at")[:15]})


@require_safe
def item_short(request, pk):
    """The short address printed on item labels."""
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
    items = Item.objects.filter(pk__in=find_items(**read_filters(request)).values("pk"))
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
    writer.writerow(["Cisco Catalyst 9200", "Switches", "General", "Device", "24-port access switch", 1, "pcs",
                     "IT Storage Room", "Shelf A2", "Cisco", "C9200-24T", "", "FOC2345X0AB", "", "", ""])
    writer.writerow(["A4 paper", "Stationery", "General", "Consumable", "", 20, "reams", "Front Office", "Cupboard",
                     "Double A", "", "", "", 5, "", ""])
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


@require_safe
def category_image(request, pk):
    category = get_object_or_404(Category.objects.exclude(image=""), pk=pk)
    try:
        stream = category.image.open("rb")
    except FileNotFoundError as exc:
        raise Http404 from exc
    head = stream.read(8)
    stream.seek(0)
    response = FileResponse(stream, content_type="image/png" if head.startswith(b"\x89PNG") else "image/jpeg")
    # The address changes with the picture, so the browser may keep it.
    response.headers["Cache-Control"] = "private, max-age=2592000"
    return response


@needs("catalogue.manage")
@require_safe
def types(request):
    return render(request, "manage/types.html", {
        "section": "types", "types": ItemType.objects.prefetch_related("fields").annotate(records=Count("items"))
                                            .order_by("is_archived", "name")})


@needs("catalogue.manage")
def type_form(request, pk=None):
    kind = get_object_or_404(ItemType, pk=pk) if pk else None
    heading = kind.name if kind else ""
    form, own = TypeForm(request.POST or None, instance=kind), type_fields_formset(request.POST or None, kind)
    form._post_clean = lambda: None
    if request.method == "POST" and form.is_valid() & own.is_valid():
        rows = [f.cleaned_data for f in own.forms if f.cleaned_data.get("label") and not f.cleaned_data.get("DELETE")]
        try:
            services.save_type(request.actor, kind, fields=rows, **form.cleaned_data)
        except ValidationError as exc:
            apply_errors(form, exc)
        else:
            messages.success(request, "Object type saved.")
            return redirect("types")
    return render(request, "manage/type_form.html", {
        "form": form, "own": own, "entry": kind, "heading": heading, "section": "types",
        "needs": [form[f"need_{name}"] for name in ItemType.RULES]})


def _entry_form(request, model, form_class, pk, template, listing, context=None, initial=None):
    entry = get_object_or_404(model, pk=pk) if pk else None
    form = form_class(request.POST or None, request.FILES or None, instance=entry, initial=initial)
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
               "location": (Location, "locations"), "itemtype": (ItemType, "types")}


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
