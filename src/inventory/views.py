import csv
import io
import re
from urllib.parse import urlencode

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, Prefetch, Q, Sum
from django.db.models.functions import Lower
from django.http import FileResponse, Http404, HttpResponse, QueryDict
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST, require_safe

from audit.models import AuditEvent
from core.models import SiteSettings
from core.web import apply_errors, attempt, needs, paginate

from . import csv_io, services
from .alerts import find_alerts
from .forms import (
    NEW,
    AddForm,
    AdjustForm,
    BulkGroupsForm,
    CategoryForm,
    EditForm,
    GroupForm,
    ImportForm,
    LocationForm,
    MoveForm,
    ProductForm,
    ReturnForm,
    SaveFilterForm,
    TakeForm,
    details_formset,
    stock_formset,
)
from .icons import ICON_SETS
from .models import COLOURS, Attachment, Category, Group, Item, Loan, Location, Logo, Pack, Product, SavedFilter, Stock
from .places import by_room, place_names
from .search import (
    CANT_USE,
    PIECE_FILTERS,
    add_facts,
    attribute_choices,
    condition_choices,
    find_items,
    find_models,
    models_without,
    sort_models,
    with_pieces,
)

MAX_TICKED = 1000

# --- Catalogue --------------------------------------------------------------


def _number(value):
    return int(value) if value and value.isascii() and value.isdigit() and len(value) < 10 else None


def ticked(request):
    """The items ticked in the catalogue. A model's own box stands for several: “12,13,14”."""
    values = ",".join([*request.POST.getlist("item"), request.POST.get("items", "")]).split(",")
    ids = list(dict.fromkeys(filter(None, map(_number, values))))[:MAX_TICKED]
    return list(Item.objects.filter(pk__in=ids).values_list("pk", flat=True))


FILTERS = ["q", "category", "brand", "model", "group", "location", "stock", "serial", "condition", "attribute", "archived"]


def read_filters(request, given=None):
    """The catalogue's filters, from the address or from a form that repeats them."""
    get = (given if given is not None else request.POST if request.method == "POST" else request.GET).get
    place = get("location", "")
    return {
        "text": get("q", "").replace("\0", "").strip()[:200],
        "category": _number(get("category")), "group": _number(get("group")), "model": _number(get("model")),
        "brand": get("brand", "").replace("\0", "").strip()[:120],
        # A location is either one exact spot (a number) or a whole room.
        "location": _number(place), **_room(place),
        "stock": get("stock") if get("stock") in {"in", "low", "out", "lent", "never"}
        or get("stock") == "given" and request.actor.can("holders.view") else "",
        "serial": get("serial") if get("serial") in {"missing", "known"} else "",
        "condition": get("condition", "").replace("\0", "").strip()[:40],
        "attribute": get("attribute", "")[:240] if re.fullmatch(r"a[0-9]{1,9}:[^\0]{1,200}", get("attribute", "")) else "",
        "archived": get("archived") == "1" and request.actor.can("items.delete"),
    }


def _room(value):
    """“room:Server Room” is everything in it, “room:Server Room › Cabinet 2” everything in that cabinet."""
    room, _, cabinet = value[5:200].replace("\0", "").partition(" › ") if value.startswith("room:") else ("", "", "")
    return {"room": room, "cabinet": cabinet}


def _choices(filters):
    """What the filter lists offer. Brands and models follow the category and the brand."""
    rooms = by_room(Location.objects.active())
    # What was never added is only in the lists when somebody asks for it.
    everything = filters["archived"] or filters["stock"] == "never"
    models = Product.objects.all() if everything else Product.objects.listed()
    categories = Category.objects.active() if everything else Category.objects.active().filter(
        Q(pk__in=models.order_by().values("category")) | Q(pk=filters["category"]))
    if filters["category"]:
        models = models.filter(category=filters["category"])
    brands = {}  # “Cisco” and “cisco” are one
    for brand in models.exclude(manufacturer="").order_by("manufacturer").values_list("manufacturer", flat=True):
        brands.setdefault(brand.lower(), brand)
    if filters["brand"]:
        models = models.filter(manufacturer__iexact=filters["brand"])
    return {"rooms": rooms, "brands": [brands[key] for key in sorted(brands)], "models": models[:500],
            "categories": categories, "groups": Group.objects.active(),
            "conditions": condition_choices(filters["category"]),
            "attributes": attribute_choices(filters["category"], filters["attribute"])}


@require_safe
def catalogue(request):
    filters = read_filters(request)
    # “#14” or “box 14” goes straight to that box, for when a label won't scan.
    if shortcut := re.fullmatch(r"(?:#|box\s+|drawer\s+)(\d{1,9})", filters["text"], re.I):
        if Location.objects.filter(pk=shortcut[1]).exists():
            return redirect("place", int(shortcut[1]))
    sort = request.GET.get("sort", "")
    site, given = SiteSettings.load(), dict(filters)
    alerts = given["alerts"] = find_alerts() if filters["stock"] == "low" else None
    found = with_pieces(sort_models(find_models(**given), sort, filters["text"]), given)
    page = paginate(request, found, site.page_size)
    page.object_list = list(page.object_list)
    if alerts is None:
        alerts = find_alerts([m.pk for m in page]) if site.low_stock_enabled and not filters["archived"] else []
    add_facts(page, alerts)
    used = _tidy_query(request.GET)
    matching = find_items(**given).filter(owner_name="").exclude(product__tracking=Product.Follow.LABEL) \
        .order_by().values("pk")
    # Only a hint, so not when a filter is about what is really there.
    hidden = 0 if filters["stock"] or any(filters[name] for name in PIECE_FILTERS) else models_without(filters).count()
    return render(request, "inventory/catalogue.html", {
        "page": page, "filters": filters, "sort": sort, **_choices(filters),
        "can_pick": any(request.actor.can(c) for c in ("inventory.export", "labels.print", "items.edit")),
        "location_value": request.GET.get("location", ""), "filtered": any(filters.values()),
        "narrowed": sum(1 for name in FILTERS[1:-1] if request.GET.get(name)),
        "available": Stock.objects.filter(item__in=matching).aggregate(n=Sum("quantity"))["n"],
        "in_use": Loan.objects.in_use().filter(item__in=matching).aggregate(n=Sum("quantity"))["n"],
        "hidden": hidden, "cant_use": CANT_USE, "saved": request.user.saved_filters.all(), "used": used, "nav": "catalogue"})


def _tidy_query(given):
    """The filters in use as part of an address, without the page number or anything unknown."""
    return urlencode({name: given[name] for name in [*FILTERS, "sort"] if given.get(name)})


@require_POST
def filter_save(request):
    """Saved filters are personal, so everyone may keep some."""
    form, query = SaveFilterForm(request.POST), _tidy_query(QueryDict(request.POST.get("query", "")[:2000]))
    if form.is_valid():
        attempt(request, services.save_filter, request.user, form.cleaned_data["name"], query,
                success=f"Saved the filter “{form.cleaned_data['name']}”.")
    else:
        messages.error(request, "Give the filter a name of up to 60 characters.")
    return redirect(f"{reverse('catalogue')}?{query}")


@require_POST
def filter_delete(request, pk):
    saved = get_object_or_404(SavedFilter, pk=pk, user=request.user)
    saved.delete()
    messages.success(request, f"Removed the filter “{saved.name}”.")
    return redirect("catalogue")


@needs("items.edit")
@require_POST
def bulk_groups(request):
    """Put the ticked items in groups, or take them out."""
    items = Item.objects.filter(pk__in=ticked(request))
    if not items:
        messages.error(request, "Tick at least one item first.")
        return redirect("catalogue")
    held = Group.objects.filter(items__in=items).distinct()
    form = BulkGroupsForm(request.POST if "save" in request.POST else None, actor=request.actor,
                          present=[g.pk for g in held])
    if form.is_bound and form.is_valid():
        try:
            changed = _change_groups(request.actor, items, form.cleaned_data)
        except ValidationError as exc:
            apply_errors(form, exc)
        else:
            messages.success(request, f"Changed the groups of {changed} item{'' if changed == 1 else 's'}.")
            return redirect("catalogue")
    return render(request, "inventory/bulk_groups.html", {
        "form": form, "items": items.with_product().order_by("product__name", "number"), "nav": "catalogue",
        "ids": ",".join(str(i.pk) for i in items)})


@transaction.atomic
def _change_groups(actor, items, data):
    add = list(data["add"])
    if data.get("new_group"):
        try:
            add.append(Group.objects.active().filter(name__iexact=data["new_group"]).first()
                       or services.save_entry(actor, Group, name=data["new_group"]))
        except ValidationError as exc:
            raise ValidationError({"new_group": exc.messages}) from exc
    if not add and not data["remove"]:
        raise ValidationError("Choose at least one group.")
    return services.change_groups(actor, items, add=add, remove=data["remove"])


# --- Models -----------------------------------------------------------------

def _history(request, object_type, ids):
    if not request.actor.can("audit.view") or request.actor.remembered:
        return []
    return AuditEvent.objects.filter(object_type=object_type, object_id__in=ids)[:10]


@require_safe
def model_detail(request, pk):
    product = get_object_or_404(Product.objects.with_totals().select_related(
        "category", "usual_location", "created_by", "updated_by"), pk=pk)
    items = list(product.items.with_totals().prefetch_related(
        "stock__location", "groups", Prefetch("loans", Loan.objects.open().select_related("holder"), to_attr="open_loans"))
        .select_related("owner").order_by("is_archived", "number", "pk"))
    gone = set(product.items.active().given_out().values_list("pk", flat=True))
    given, items = [i for i in items if i.pk in gone], [i for i in items if i.pk not in gone]
    if len(items) == 1 and not given and not items[0].is_piece:
        return redirect("item", items[0].pk)  # that page has everything about both
    current = [i for i in items if not i.is_archived]
    return render(request, "inventory/model.html", {
        "product": product, "items": current, "archived": items[len(current):], "nav": "catalogue",
        "given": given if request.actor.can("holders.view") else [],
        "places": any(q.quantity for i in current for q in i.stock.all()),
        "lent": sum(loan.quantity for i in current if not i.is_personal for loan in i.open_loans if not loan.for_good),
        "personal": sum(1 for i in current if i.is_personal),
        "without_serial": sum(1 for i in current if i.is_piece and not i.serial_number),
        "label_ids": ",".join(str(i.pk) for i in current[:MAX_TICKED]),
        "is_low": product.low_stock_at is not None and product.total <= product.low_stock_at,
        "history": _history(request, "product", [product.pk])})


@needs("items.edit")
def model_edit(request, pk):
    product = get_object_or_404(Product.objects.select_related("category"), pk=pk)
    heading = str(product)
    form = ProductForm(request.POST or None, request.FILES or None, product=product)
    if request.method == "POST" and form.is_valid():
        try:
            services.update_product(
                request.actor, product, expected_version=form.cleaned_data["version"], image=form.cleaned_data["photo"],
                remove_image=form.cleaned_data.get("remove_photo", False), **form.shared_values())
        except ValidationError as exc:
            apply_errors(form, exc)
        else:
            messages.success(request, "Model saved.")
            return redirect("model", pk)
    return render(request, "inventory/model_form.html", {
        "form": form, "product": product, "heading": heading, "nav": "catalogue", "brands": _brands(),
        "count": product.items.count()})


def _brands():
    return Product.objects.exclude(manufacturer="").order_by("manufacturer").values_list(
        "manufacturer", flat=True).distinct()[:300]


@needs("items.edit")
def model_serials(request, pk):
    """Fill in serial numbers later, all on one page."""
    product = get_object_or_404(Product.objects.select_related("category"), pk=pk)
    pieces = list(product.items.active().pieces().prefetch_related("stock__location"))
    problem = ""
    if request.method == "POST":
        typed = {i.pk: request.POST.get(f"serial_{i.pk}", "").replace("\0", "")[:200] for i in pieces}
        try:
            changed = services.set_serial_numbers(request.actor, product, typed)
        except ValidationError as exc:
            problem = " ".join(exc.messages)
            for piece in pieces:
                piece.serial_number = typed[piece.pk]
        else:
            messages.success(request, f"Saved {changed} serial number{'' if changed == 1 else 's'}.")
            return redirect("model", pk)
    return render(request, "inventory/model_serials.html", {
        "product": product, "pieces": pieces, "problem": problem, "nav": "catalogue"})


@needs("items.delete")
@require_POST
def model_archive(request, pk):
    product = get_object_or_404(Product, pk=pk)
    archive = request.POST.get("archive") == "1"
    attempt(request, services.set_product_archived, request.actor, product, archive,
            success=f"Archived {product}." if archive else f"Restored {product}.")
    return redirect("model", pk)


@needs("items.delete")
def model_delete(request, pk):
    product = get_object_or_404(Product.objects.with_totals(), pk=pk)
    if request.method == "POST":
        if attempt(request, services.delete_product, request.actor, product, success=f"Deleted {product}."):
            return redirect("catalogue")
        return redirect("model", pk)
    return render(request, "inventory/model_delete.html", {
        "product": product, "count": product.items.count(), "nav": "catalogue"})


def _picture(field):
    """A picture that belongs to a category or a model."""
    try:
        stream = field.open("rb")
    except FileNotFoundError as exc:
        raise Http404 from exc
    head = stream.read(8)
    stream.seek(0)
    response = FileResponse(stream, content_type="image/png" if head.startswith(b"\x89PNG") else "image/jpeg")
    # The address changes with the picture, so the browser may keep it.
    response.headers["Cache-Control"] = "private, max-age=2592000"
    return response


@require_safe
def model_image(request, pk):
    return _picture(get_object_or_404(Product.objects.exclude(image=""), pk=pk).image)


# --- One piece or counted amount ----------------------------------------------

@require_safe
def item_detail(request, pk):
    item = get_object_or_404(Item.objects.with_totals().select_related(
        "product__category", "product__usual_location", "owner", "created_by", "updated_by"), pk=pk)
    files = list(item.attachments.all())
    product = item.product
    siblings = product.items.exclude(pk=pk).count()
    whole = Product.objects.with_totals().get(pk=product.pk).total if siblings else item.total
    # Somebody else's own thing: looking is fine, and so is putting it back.
    locked = item.is_personal and item.owner != request.user and not request.actor.can("holders.manage")
    may_change = not item.is_archived and request.actor.can("stock.update") and not locked
    loans = list(item.loans.open().with_people())
    return render(request, "inventory/item.html", {
        "item": item, "product": product, "siblings": siblings, "whole": whole, "locked": locked,
        "may_take": may_take(request.actor) and not item.is_archived and not locked and item.total,
        "may_return": may_take(request.actor),
        "can_take_over": item.is_piece and not locked and any(
            not loan.for_good and loan.holder != request.user for loan in loans) and may_take(request.actor),
        "groups": item.groups.all(), "stock": item.stock.select_related("location"),
        "history": _history(request, "item", [item.pk]), "nav": "catalogue",
        "images": [f for f in files if f.is_image], "documents": [f for f in files if not f.is_image],
        "is_low": product.low_stock_at is not None and whole <= product.low_stock_at,
        "can_split": may_change and request.actor.can("items.edit") and not item.is_piece and item.total
        and (item.total > 1 or product.category.by_piece),
        "move_form": MoveForm(item=item, auto_id="move_%s"), "add_form": AdjustForm(item=item, auto_id="add_%s"),
        "loans": loans})


@needs("items.add")
def item_new(request):
    initial, place = None, None
    if request.method == "GET":
        initial, place = _starting_point(request)
    form = AddForm(request.POST or None, request.FILES or None, initial=initial, actor=request.actor,
                   unsorted=SiteSettings.load().unsorted_group_id)
    stock = stock_formset(request.POST or None, place=place, may_create=request.actor.can("locations.manage"))
    # Both are checked, so every problem shows at once.
    if request.method == "POST" and form.is_valid() & stock.is_valid():
        try:
            product, items = _add(request.actor, form, stock)
        except ValidationError as exc:
            apply_errors(form, exc)
        else:
            amount = sum(quantity for _, quantity in form.stock)
            messages.success(request, f"Added {amount} × {product}." if amount else
                             f"Added {product}. None are in stock yet.")
            if "another" in request.POST:
                here = f"&place={form.stock[0][0].pk}" if form.stock else ""
                return redirect(f"{reverse('item_new')}?model={product.pk}{here}")
            return redirect("item", items[0].pk) if len(items) == 1 else redirect("model", product.pk)
    return render(request, "inventory/item_form.html", {
        "form": form, "stock": stock, "nav": "catalogue", "brands": _brands(), **_places()})


def _places():
    return {"has_locations": Location.objects.active().exists(),
            **place_names()}


def _starting_point(request):
    """Links into the form can choose a model, a category, a place, a group or a name."""
    get = request.GET.get
    start = {"name": request.GET["name"].replace("\0", "")[:160]} if get("name") else {}
    place = Location.objects.active().filter(pk=_number(get("place")) or 0).first()
    product = Product.objects.filter(pk=_number(get("model")) or 0, category__is_archived=False) \
        .select_related("usual_location").first()
    if product:
        start.update(model=product.pk, category=str(product.category_id))
        usual = product.usual_location
        place = place or (usual if usual and not usual.is_archived else None)
    elif Category.objects.active().filter(pk=_number(get("category")) or 0).exists():
        start["category"] = get("category")
    if group := _number(get("group")):
        start["groups"] = [group]
    if get("mine"):
        start["owned"] = "me"
    return start, place


@transaction.atomic
def _add(actor, form, stock):
    """All or nothing: a mistake also undoes a category or location made along the way."""
    data, serials = form.cleaned_data, form.serial_list()
    form.stock = stock.rows(actor, len(serials))
    product = data["model"] if isinstance(data.get("model"), Product) else _new_model(actor, form)
    items = services.add_items(actor, product, stock=form.stock, serials=serials, groups=form.chosen_groups(),
                               notes=data["notes"], extra=form.extra_values(), **form.owner_values())
    if serials and not items:
        raise ValidationError({"serials": "Say where these are, below."})
    return product, items


def _new_model(actor, form):
    data = form.cleaned_data
    values = form.shared_values()
    if data["category"] == NEW:
        pieces = data.get("new_category_tracking") == Category.Tracking.PIECES
        try:
            values["category"] = services.save_entry(
                actor, Category, name=data["new_category"], image=data.get("new_category_image"),
                tracking=data.get("new_category_tracking") or Category.Tracking.COUNTED,
                serial_numbers="optional" if pieces else "hidden")
        except ValidationError as exc:
            raise ValidationError({"new_category": exc.messages}) from exc
    same = services.find_product(**{name: values[name] or ("pcs" if name == "unit" else "")
                                    for name in ("category", *Product.IDENTITY)})
    if same:
        return same  # typed again instead of chosen from the list
    try:
        return services.create_product(actor, image=data["photo"], **values)
    except ValidationError as exc:
        if data["photo"] and not hasattr(exc, "error_dict"):
            raise ValidationError({"photo": exc.messages}) from exc
        raise


@needs("items.edit")
def item_edit(request, pk):
    item = get_object_or_404(Item.objects.with_product(), pk=pk)
    heading = str(item)
    form = EditForm(request.POST or None, request.FILES or None, item=item, actor=request.actor,
                    unsorted=SiteSettings.load().unsorted_group)
    stock = stock_formset(request.POST or None, item, may_create=request.actor.can("locations.manage")) \
        if request.actor.can("stock.update") else None
    if request.method == "POST" and form.is_valid() & (stock is None or stock.is_valid()):
        try:
            _save(request.actor, item, form, stock)
        except ValidationError as exc:
            apply_errors(form, exc)
        else:
            messages.success(request, "Item saved.")
            return redirect("item", pk)
    return render(request, "inventory/item_edit.html", {
        "form": form, "stock": stock, "item": item, "heading": heading, "nav": "catalogue", "brands": _brands(),
        "siblings": item.product.items.exclude(pk=pk).count(), **_places()})


@transaction.atomic
def _save(actor, item, form, stock):
    data, target = form.cleaned_data, form.moving()
    if form.shared and target is None:
        services.update_product(actor, item.product, expected_version=data["model_version"], image=data["photo"],
                                remove_image=data.get("remove_photo", False), **form.shared_values())
    # Changing the category may have changed the item as well, so its own version is compared before that.
    if data["version"] is not None and Item.objects.get(pk=item.pk).version != data["version"]:
        raise ValidationError("Someone else changed this item while you were editing it. "
                              "Open it again to see their changes, then redo yours.", code="conflict")
    try:
        if data.get("owned"):
            services.set_owner(actor, item, **form.owner_values())
        services.update_item(actor, item, stock=stock.rows(actor) if stock is not None else None, product=target,
                             groups=form.chosen_groups(), extra=form.extra_values(), **form.own_values())
    except ValidationError as exc:
        if "description" in getattr(exc, "error_dict", {}):
            exc.error_dict["about"] = exc.error_dict.pop("description")
        raise


@needs("items.edit")
@require_POST
def item_split(request, pk):
    """Turn a counted amount into numbered pieces."""
    item = get_object_or_404(Item, pk=pk)
    pieces = attempt(request, services.split_item, request.actor, item)
    if not pieces:
        return redirect("item", pk)
    messages.success(request, f"Split into {len(pieces)} piece{'' if len(pieces) == 1 else 's'}.")
    return redirect("model", item.product_id)


@needs("stock.update")
@require_POST
def item_adjust(request, pk):
    item = get_object_or_404(Item, pk=pk)
    form = AdjustForm(request.POST, item=item)
    if form.is_valid():
        data = form.cleaned_data
        take = request.POST.get("direction") == "take"
        if take and not item.is_consumable:
            return redirect("item_take", pk)  # there it is asked who gets it
        attempt(request, services.adjust_stock, request.actor, item, data["location"],
                -data["amount"] if take else data["amount"], data["note"],
                success=f"{'Took' if take else 'Added'} {data['amount']} at {data['location']}.")
    else:
        messages.error(request, "Choose a location and enter a whole number above zero.")
    return redirect("item", pk)


# --- Who has what -------------------------------------------------------------

def may_take(actor):
    return actor.can("boxes.use") or actor.can("stock.update")


@needs("boxes.use", "stock.update")
def item_take(request, pk):
    """Take one thing, or give it to somebody, from its own page."""
    item = get_object_or_404(Item.objects.with_product().with_totals(), pk=pk)
    places = [s for s in item.stock.select_related("location") if s.quantity]
    if not places or item.is_archived:
        messages.error(request, f"There is no “{item}” in stock to take.")
        return redirect("item", pk)
    form = TakeForm(request.POST or None, actor=request.actor)
    amount = _number(request.POST.get("amount")) if request.method == "POST" else 1
    source = next((s.location for s in places if s.location_id == _number(request.POST.get("location"))), None) \
        if request.method == "POST" else places[0].location
    if request.method == "POST" and form.is_valid():
        try:
            if source is None or not amount:
                raise ValidationError("Choose where you take it from, and how many.")
            loan = services.take(request.actor, item, source, amount, **form.details())
        except ValidationError as exc:
            apply_errors(form, exc)
        else:
            messages.success(request, taken_text([loan]))
            return redirect("item", pk)
    return render(request, "inventory/take.html", {
        "item": item, "form": form, "places": places, "amount": amount, "source": source, "nav": "catalogue"})


def taken_text(loans):
    """What just happened, and what is expected now."""
    names = ", ".join(str(loan.item) if loan.item.is_piece else f"{loan.quantity} × {loan.item}" for loan in loans[:4])
    names += f" and {len(loans) - 4} more" if len(loans) > 4 else ""
    first = loans[0]
    if first.holder_id == first.lent_by_id:
        return f"Took {names}. You find it under “My items” until you put it back."
    return f"Gave {names} to {first.held_by}." + ("" if first.for_good else " It stays listed as in use.")


@needs("boxes.use", "stock.update")
@require_POST
def item_take_over(request, pk):
    """“I have it now”, after scanning the label on something that a colleague had."""
    item = get_object_or_404(Item.objects.with_product(), pk=pk)
    attempt(request, services.take_over, request.actor, item, success=f"{item} is now under your name.")
    return redirect("item", pk)


RETURN_TO = {"loans": "loans", "given": "given", "mine": "my_items"}


def _after_loan(request, loan):
    page = RETURN_TO.get(request.POST.get("next") or request.GET.get("next"))
    return redirect(page) if page else redirect("item", loan.item_id)


@needs("boxes.use", "stock.update")
def loan_return(request, pk):
    """One tap puts it back where it came from. The page behind “Somewhere else” asks where, and how many."""
    loan = get_object_or_404(Loan.objects.with_people(), pk=pk)
    if request.method == "POST" and "location" not in request.POST:
        attempt(request, services.give_back, request.actor, loan, success=f"Put back in {loan.source}.")
        return _after_loan(request, loan)
    form = ReturnForm(request.POST or None, loan=loan)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():  # a new place isn't kept if the rest goes wrong
                place = form.place(request.actor)
                services.give_back(request.actor, loan, place, form.cleaned_data.get("amount"))
        except ValidationError as exc:
            apply_errors(form, exc)
        else:
            messages.success(request, f"Put back in {place}.")
            return _after_loan(request, loan)
    return render(request, "inventory/return.html", {
        "loan": loan, "form": form, "next": request.POST.get("next") or request.GET.get("next", ""), "nav": "loans",
        **place_names()})


@needs("boxes.use", "stock.update")
def loan_pass(request, pk):
    """Give what you have to somebody else."""
    loan = get_object_or_404(Loan.objects.with_people().open(), pk=pk)
    if request.user.pk not in (loan.holder_id, loan.lent_by_id):
        request.actor.require("holders.manage")
    form = TakeForm(request.POST or None, actor=request.actor, for_others=True)
    amount = (_number(request.POST.get("amount")) or 0) if request.POST.get("amount") else loan.quantity
    if request.method == "POST" and form.is_valid():
        try:
            new = services.pass_on(request.actor, loan, quantity=amount, **form.details())
        except ValidationError as exc:
            apply_errors(form, exc)
        else:
            messages.success(request, f"{new.item} is now with {new.held_by}.")
            return _after_loan(request, loan)
    return render(request, "inventory/pass.html", {
        "loan": loan, "form": form, "amount": amount, "next": request.POST.get("next") or request.GET.get("next", ""),
        "nav": "loans"})


@needs("holders.manage")
@require_POST
def loan_close(request, pk):
    loan = get_object_or_404(Loan.objects.with_people(), pk=pk)
    attempt(request, services.close_entry, request.actor, loan, success=f"Closed the entry for {loan.item}.")
    return _after_loan(request, loan)


@require_safe
def loans(request):
    """Everybody sees what is in use and where it belongs. Names are for those who may see them."""
    ended = Loan.objects.exclude(returned_at=None).with_people().order_by("-returned_at")
    return render(request, "inventory/loans.html", {
        "loans": Loan.objects.in_use().with_people(), "nav": "loans", "names": request.actor.can("holders.view"),
        "may_return": may_take(request.actor), "given_count": Loan.objects.given().count(),
        "returned": ended[:15] if request.actor.can("holders.view") else []})


@needs("holders.view")
@require_safe
def given(request):
    return render(request, "inventory/given.html", {
        "loans": Loan.objects.given().with_people().order_by("-lent_at"), "nav": "loans",
        "may_return": may_take(request.actor)})


@require_safe
def my_items(request):
    """What I took and should bring back, and what is my own."""
    me = request.user
    return render(request, "inventory/mine.html", {
        "taken": Loan.objects.in_use().filter(holder=me).with_people(),
        "handed": Loan.objects.in_use().filter(lent_by=me).exclude(holder=me).with_people(),
        "owned": me.owned_items.active().with_product().with_totals().prefetch_related(
            "stock__location", "groups", Prefetch("loans", Loan.objects.open().select_related("holder"),
                                                  to_attr="open_loans")).order_by("product__name", "number", "pk"),
        "may_return": may_take(request.actor), "nav": "mine"})


@require_safe
def item_short(request, pk):
    """The address on item labels from before version 1.6.1, and where the newer ones lead after signing in."""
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
    item = get_object_or_404(Item.objects.with_product().with_totals(), pk=pk)
    if request.method == "POST":
        if not attempt(request, services.delete_item, request.actor, item, success=f"Deleted {item}."):
            return redirect("item", pk)
        left = Product.objects.filter(pk=item.product_id).exists()
        return redirect("model", item.product_id) if left else redirect("catalogue")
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
    filters = read_filters(request)
    items = Item.objects.filter(pk__in=find_items(**filters).values("pk"))
    out = io.StringIO()
    out.write("\ufeff")  # makes Excel read it as UTF-8
    # What was never added isn't in the catalogue, but leaving it out of a copy of everything would lose it.
    empty = Product.objects.none() if filters["stock"] not in ("", "never") or any(filters[n] for n in PIECE_FILTERS) \
        else models_without(filters)
    csv_io.export_csv(request.actor, out, items, empty)
    return _csv(out.getvalue(), f"inventory-{timezone.localdate():%Y-%m-%d}.csv")


@needs("inventory.import")
@require_safe
def import_template(request):
    out = io.StringIO()
    out.write("\ufeff")
    writer = csv.writer(out)
    writer.writerow(csv_io.COLUMNS)
    for example in csv_io.EXAMPLES:
        writer.writerow([example.get(column, "") for column in csv_io.COLUMNS])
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
        "section": "categories", "categories": Category.objects.prefetch_related("fields").annotate(
            records=Count("products")).order_by("is_archived", Lower("name"))})


@require_safe
def category_image(request, pk):
    return _picture(get_object_or_404(Category.objects.exclude(image=""), pk=pk).image)


@require_safe
def logo(request, pk):
    return _picture(get_object_or_404(Logo.objects.exclude(image=""), pk=pk).image)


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
    category = get_object_or_404(Category, pk=pk) if pk else None
    heading = category.name if category else ""
    form = CategoryForm(request.POST or None, request.FILES or None, instance=category)
    details = details_formset(request.POST or None, category)
    form._post_clean = lambda: None
    if request.method == "POST" and form.is_valid() & details.is_valid():
        rows = [f.cleaned_data for f in details.forms if f.cleaned_data.get("label") and not f.cleaned_data.get("DELETE")]
        try:
            saved = services.save_entry(request.actor, Category, category, details=rows, **form.cleaned_data)
        except ValidationError as exc:
            apply_errors(form, exc)
        else:
            messages.success(request, f"Saved {saved}.")
            return redirect("categories")
    return render(request, "manage/category_form.html", {
        "form": form, "own": details, "entry": category, "heading": heading, "section": "categories",
        "icon_sets": ICON_SETS, "colours": COLOURS,
        "logo_packs": Pack.objects.filter(logos__isnull=False).distinct().prefetch_related("logos"),
        "needs": [form[f"need_{name}"] for name in Category.RULES if name != "serial_number"],
        "counted": Item.objects.active().filter(product__category=category, number=None).count() if category else 0})


@needs("catalogue.manage")
@require_safe
def groups(request):
    return render(request, "manage/groups.html", {
        "section": "groups", "groups": Group.objects.annotate(
            records=Count("items", filter=Q(items__is_archived=False))).order_by("is_archived", Lower("name"))})


@needs("catalogue.manage")
def group_form(request, pk=None):
    return _entry_form(request, Group, GroupForm, pk, "manage/group_form.html", "groups")


@needs("locations.manage")
@require_safe
def locations(request):
    places = list(Location.objects.prefetch_related("stock"))
    for place in places:
        place.records = sum(1 for s in place.stock.all() if s.quantity)
    return render(request, "manage/locations.html", {"section": "locations", "rooms": by_room(places)})


@needs("locations.manage")
def location_form(request, pk=None):
    start = {name: request.GET.get(name, "")[:80] for name in ("room", "cabinet")}
    if start["room"]:
        start["kind"] = Location.Kind.BOX if start["cabinet"] else Location.Kind.SHELF
    return _entry_form(request, Location, LocationForm, pk, "manage/location_form.html", "locations",
                       place_names(), initial=start if not pk else None)


ENTRY_KINDS = {"category": (Category, "categories"), "group": (Group, "groups"),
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
