"""What opens when someone scans the QR label on a box, drawer or shelf."""
from django.contrib import messages
from django.contrib.auth.decorators import login_not_required
from django.core.exceptions import ValidationError
from django.db.models import F, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.crypto import constant_time_compare
from django.views.decorators.http import require_POST, require_safe

from core.models import SiteSettings
from core.web import apply_errors, needs

from . import services
from .forms import NumberedForm
from .models import Category, Item, Location, Product, Stock
from .places import place_names
from .search import find_items, find_models, sort_items, sort_models
from .services import MAX_QUANTITY


def _amount(value):
    value = (value or "").strip()
    if value.isascii() and value.isdigit() and int(value[:12]) <= MAX_QUANTITY:
        return int(value)
    raise ValidationError("Enter a whole number.")


def _contents(place):
    return Stock.objects.filter(location=place, item__is_archived=False).select_related("item__product__category") \
        .order_by("item__product__name", "item__product", "item__number")


def _suggest(place, text):
    """Matching items, with whatever is already in this box first."""
    if len(text) < 2:
        return []
    here = set(_contents(place).values_list("item_id", flat=True))
    found = list(sort_items(find_items(text=text), text)[:12])
    return sorted(found, key=lambda item: item.pk not in here)


def _models_to_add(text):
    if len(text) < 2:
        return []
    models = find_models(text=text).filter(category__tracking=Category.Tracking.PIECES, category__is_archived=False)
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
        # A model that is followed piece by piece gets new pieces through the normal form.
        "models": _models_to_add(text) if action == "put" and request.actor.can("items.add") else []}
    if request.GET.get("part"):  # live results while typing
        return render(request, "scan/matches.html", context)
    return render(request, "scan/place.html", context)


def _public_contents(place):
    """Names and quantities only. Piece and serial numbers are for people who sign in."""
    return _contents(place).filter(quantity__gt=0).order_by().values(
        name=F("item__product__name"), unit=F("item__product__unit")).annotate(
        quantity=Sum("quantity")).order_by("name", "unit")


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


@require_POST
def place_put(request, number):
    spot = get_object_or_404(Location, pk=number)
    try:
        amount = _amount(request.POST.get("amount"))
        if request.POST.get("item"):
            item = get_object_or_404(Item, pk=_amount(request.POST["item"]))
            services.put_in(request.actor, spot, item, amount)
        else:
            item = services.put_in_new(request.actor, spot, request.POST.get("name", "").replace("\0", ""), amount,
                                       request.FILES.get("photo"))
    except ValidationError as exc:
        messages.error(request, " ".join(exc.messages))
    else:
        messages.success(request, f"Put in {item}." if item.is_piece else f"Put in {amount} × {item}.")
    return redirect("place_action", number, "put")


@require_POST
def place_take(request, number):
    spot = get_object_or_404(Location, pk=number)
    try:
        item = get_object_or_404(Item, pk=_amount(request.POST.get("item")))
        amount = _amount(request.POST.get("amount"))
        left = services.take_out(request.actor, spot, item, amount)
    except ValidationError as exc:
        messages.error(request, " ".join(exc.messages))
    else:
        messages.success(request, f"Took {item}." if item.is_piece else f"Took {amount} × {item}. {left} left here.")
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
