"""What opens when someone scans the QR label on a box, drawer or shelf."""
import time

from django.contrib import messages
from django.contrib.auth.decorators import login_not_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F, Prefetch, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.crypto import constant_time_compare
from django.views.decorators.http import require_POST, require_safe

from core.models import SiteSettings
from core.web import apply_errors, attempt, needs

from . import services
from .forms import NumberedForm, TakeForm
from .models import Category, Item, Loan, Location, Product, ProductAttribute, Stock
from .places import place_names
from .search import find_items, find_models, sort_items, sort_models
from .services import MAX_QUANTITY
from .views import _number, taken_text

UNDO_FOR = 600  # seconds


def _amount(value):
    value = (value or "").strip()
    if value.isascii() and value.isdigit() and int(value[:12]) <= MAX_QUANTITY:
        return int(value)
    raise ValidationError("Enter a whole number.")


def _contents(place):
    return Stock.objects.filter(location=place, item__is_archived=False) \
        .select_related("item__product__category", "item__owner", "item__variant") \
        .order_by("item__product__name", "item__product", "item__number")


def _suggest(place, text):
    """Matching items, with whatever is already in this box first."""
    if len(text) < 2:
        return []
    here = set(_contents(place).values_list("item_id", flat=True))
    found = list(sort_items(find_items(text=text, with_given=True), text).prefetch_related(
        Prefetch("loans", Loan.objects.open().select_related("holder"), to_attr="open_loans"))[:12])
    return sorted(found, key=lambda item: item.pk not in here)


def _models_to_add(text):
    if len(text) < 2:
        return []
    pieces = Q(tracking=Product.Follow.PIECES) | Q(tracking="", category__tracking=Category.Tracking.PIECES)
    versions = ProductAttribute.objects.filter(level=ProductAttribute.Level.VERSION, is_off=False)
    models = find_models(text=text, with_new=True).filter(
        pieces | Q(pk__in=versions.values("product")), category__is_archived=False)
    return sort_models(models, text=text)[:4]


@require_safe
def place(request, number, action=""):
    spot = get_object_or_404(Location.objects.select_related("checked_by"), pk=number)
    may_use = (request.actor.can("boxes.use") or request.actor.can("stock.update")) and not spot.is_archived
    if action not in ("", "put", "take", "check") or (action and not may_use):
        return redirect("place", number)
    text = request.GET.get("q", "").strip()[:160]
    contents = _contents(spot)
    context = {
        "place": spot, "action": action, "may_use": may_use, "q": text,
        "contents": contents if action == "check" else contents.filter(quantity__gt=0),
        "matches": _suggest(spot, text) if action == "put" else [],
        "known": action == "put" and Product.objects.current().filter(name__iexact=text).exists(),
        # New pieces, and new versions, are added with the normal form.
        "models": _models_to_add(text) if action == "put" and request.actor.can("items.add") else []}
    if action == "put":
        out = Loan.objects.in_use().with_people()
        context["mine"] = out.filter(holder=request.user)
        context["belongs"] = out.filter(source=spot).exclude(holder=request.user)[:30]
    if action == "take":
        context.update(_to_take(request, contents.filter(quantity__gt=0)), form=TakeForm(actor=request.actor))
    context["undo"] = _undo(request, number)
    if request.GET.get("part"):  # live results while typing
        return render(request, "scan/matches.html", context)
    return render(request, "scan/place.html", context)


def _public_contents(place):
    """Names and quantities only. Piece and serial numbers are for people who sign in, and what
    belongs to a person is nobody else's business."""
    return _contents(place).filter(quantity__gt=0, item__owner_name="").order_by().values(
        name=F("item__product__name"), version=F("item__variant__name"), unit=F("item__product__unit"),
        follow=F("item__product__tracking")).annotate(quantity=Sum("quantity")).order_by("name", "version", "unit")


@login_not_required
@require_safe
def place_public(request, number, code):
    """Where a printed label leads. Looking needs no account; doing anything does.

    The code on the label can't be guessed, so nobody can page through the shelves
    by trying numbers. Without the right code this is just the way to the sign-in.
    """
    if not request.user.is_authenticated and SiteSettings.load().public_labels:
        spot = Location.objects.active().filter(pk=number).first()
        if spot and constant_time_compare(spot.code, code.upper()):
            return render(request, "scan/public.html", {
                "place": spot, "contents": _public_contents(spot)})
    return redirect("place", number)


@login_not_required
@require_safe
def item_public(request, pk, code):
    """What the label on a thing says to anybody: what it is and where it belongs.

    No names, serial number or notes. As with places, only the label has the code.
    """
    if not request.user.is_authenticated and SiteSettings.load().public_labels:
        item = Item.objects.active().with_product().with_totals().filter(pk=pk).first()
        if item and constant_time_compare(item.code, code.upper()):
            return render(request, "scan/public_item.html", {
                "item": item, "product": item.product, "used": item.loans.open().exists(),
                "places": [s.location for s in item.stock.select_related("location") if s.quantity]
                or list({loan.source for loan in item.loans.in_use().select_related("source")})})
    return redirect("item", pk)


@require_POST
def place_put(request, number):
    spot = get_object_or_404(Location, pk=number)
    try:
        amount = _amount(request.POST.get("amount"))
        if request.POST.get("loan"):
            item = services.give_back(request.actor, get_object_or_404(Loan, pk=_amount(request.POST["loan"])), spot,
                                      amount).item
        elif request.POST.get("item"):
            item = get_object_or_404(Item, pk=_amount(request.POST["item"]))
            services.put_in(request.actor, spot, item, amount)
        else:
            item = services.put_in_new(request.actor, spot, request.POST.get("name", "").replace("\0", ""), amount,
                                       request.FILES.get("photo"))
    except ValidationError as exc:
        messages.error(request, " ".join(exc.messages))
    else:
        messages.success(request, f"Put in {item}." if item.is_piece or item.product.by_label else f"Put in {amount} × {item}.")
    return redirect("place_action", number, "put")


def _to_take(request, contents, ticked=()):
    """What is here: things that are used up, things that somebody will have, and other people's own things."""
    rows = {"consumables": [], "devices": [], "locked": [], "labels": [], "stopped": []}
    manager = request.actor.can("holders.manage")
    for row in contents:
        row.ticked = row.item_id in ticked
        if row.item.is_personal and row.item.owner != request.user and not manager:
            rows["locked"].append(row)
        elif row.item.product.by_label and not row.item.is_piece:
            rows["labels"].append(row)
        elif (row.item.condition_label or {}).get("stops"):
            rows["stopped"].append(row)
        else:
            rows["consumables" if row.item.is_consumable else "devices"].append(row)
    if len(rows["devices"]) == 1 and not rows["consumables"]:
        rows["devices"][0].ticked = True  # nothing else it could be
    return rows


@require_POST
def place_take(request, number):
    spot = get_object_or_404(Location, pk=number)
    if "item" not in request.POST:
        return _take_devices(request, spot)
    try:
        item = get_object_or_404(Item.objects.with_product(), pk=_amount(request.POST.get("item")))
        amount = _amount(request.POST.get("amount"))
        left = services.take_out(request.actor, spot, item, amount)
    except ValidationError as exc:
        messages.error(request, " ".join(exc.messages))
    else:
        messages.success(request, f"Took {amount} × {item}. {left} left here.")
        _can_undo(request, spot, stock=[item.pk, amount])
    return redirect("place_action", number, "take")


@require_POST
def place_label(request, number):
    """One tap for what nobody counts: it exists here, it runs low, or there is none."""
    spot = get_object_or_404(Location, pk=number)
    request.actor.require("boxes.use", "stock.update")
    item = get_object_or_404(Item.objects.with_product(), pk=_number(request.POST.get("item")) or 0)
    key = request.POST.get("condition", "")
    if attempt(request, services.label_at, request.actor, spot, item, key):
        messages.success(request, f"{item}: {item.product.condition(key)['name']}.")
    return redirect("place_action", number, "put" if request.POST.get("from") == "put" else "take")


def _take_devices(request, spot):
    """Everything that is ticked, for one person and one reason."""
    request.actor.require("boxes.use", "stock.update")
    form = TakeForm(request.POST, actor=request.actor)
    ticked = [int(v) for v in request.POST.getlist("pick") if v.isascii() and v.isdigit() and len(v) < 10][:200]
    if form.is_valid():
        try:
            picks = [(item, 1 if item.is_piece else _amount(request.POST.get(f"amount_{item.pk}")))
                     for item in Item.objects.with_product().filter(pk__in=ticked)]
            loans = services.take_many(request.actor, spot, picks, **form.details())
        except ValidationError as exc:
            apply_errors(form, exc)
        else:
            messages.success(request, taken_text(loans))
            _can_undo(request, spot, loans=[loan.pk for loan in loans])
            return redirect("place", spot.pk)
    contents = _contents(spot).filter(quantity__gt=0)
    return render(request, "scan/place.html", {
        "place": spot, "action": "take", "may_use": True, "contents": contents, "form": form,
        **_to_take(request, contents, ticked)})


def _can_undo(request, spot, **what):
    request.session["undo"] = {"place": spot.pk, "until": int(time.time()) + UNDO_FOR, **what}


def _undo(request, number):
    """The last thing taken here, while it is fresh. It is kept on the server, so nobody can make one up."""
    last = request.session.get("undo") or {}
    return last if last.get("place") == number and last.get("until", 0) > time.time() else None


@require_POST
def place_undo(request, number):
    spot = get_object_or_404(Location, pk=number)
    request.actor.require("boxes.use", "stock.update")
    last = _undo(request, number)
    request.session.pop("undo", None)
    if not last:
        messages.error(request, "This can't be undone any more. Use Put instead.")
        return redirect("place", number)
    try:
        with transaction.atomic():
            for loan in Loan.objects.filter(pk__in=last.get("loans", [])):
                services.give_back(request.actor, loan, spot)
            if last.get("stock"):
                item = Item.objects.with_product().filter(pk=last["stock"][0]).first()
                if item is None:
                    raise ValidationError("This item was deleted meanwhile.")
                services.put_in(request.actor, spot, item, last["stock"][1])
    except ValidationError as exc:
        messages.error(request, " ".join(exc.messages))
    else:
        messages.success(request, "Undone. It's back in here.")
    return redirect("place_action", number, "take")


@require_POST
def place_check(request, number):
    spot = get_object_or_404(Location, pk=number)
    try:
        counts = {_amount(key[6:]): (_amount(request.POST.get(f"was_{key[6:]}")), _amount(value))
                  for key, value in request.POST.items() if key.startswith("count_")}
        changed = services.check_contents(request.actor, spot, counts)
    except ValidationError as exc:
        messages.error(request, " ".join(exc.messages))
        return redirect("place_action", number, "check")
    messages.success(request, f"Checked. {changed} count{'s' if changed != 1 else ''} corrected." if changed
                     else "Checked. Everything was right.")
    return redirect("place", number)


# --- Labels -----------------------------------------------------------------

@needs("locations.manage")
def add_numbered(request):
    form = NumberedForm(request.POST or None, initial={
        name: request.GET.get(name, "")[:80] for name in ("room", "cabinet")} | {"count": 10})
    if request.method == "POST" and form.is_valid():
        try:
            made = services.add_numbered(request.actor, **form.cleaned_data)
        except ValidationError as exc:
            apply_errors(form, exc)
        else:
            messages.success(request, f"Added {len(made)}. Print these labels and stick them on.")
            return redirect(f"{reverse('labels')}?{'&'.join(f'n={s.pk}' for s in made)}")
    return render(request, "scan/add_numbered.html", {"form": form, "section": "locations", **place_names()})
