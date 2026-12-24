"""What opens when someone scans the QR label on a box, drawer or shelf."""
import segno
from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST, require_safe

from core.web import apply_errors, needs

from . import services
from .forms import NumberedForm
from .models import Item, Location, Stock
from .search import find_items, sort_items
from .services import MAX_QUANTITY


def _amount(value):
    value = (value or "").strip()
    if value.isascii() and value.isdigit() and int(value[:12]) <= MAX_QUANTITY:
        return int(value)
    raise ValidationError("Enter a whole number.")


def _contents(place):
    return Stock.objects.filter(location=place, item__is_archived=False).select_related("item__group__category") \
        .order_by("item__name")


def _suggest(place, text):
    """Matching items, with whatever is already in this box first."""
    if len(text) < 2:
        return []
    here = set(_contents(place).values_list("item_id", flat=True))
    found = list(sort_items(find_items(text=text), "", text)[:12])
    return sorted(found, key=lambda item: item.pk not in here)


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
        "known": action == "put" and Item.objects.active().filter(name__iexact=text).exists()}
    if request.GET.get("part"):  # live results while typing
        return render(request, "scan/matches.html", context)
    return render(request, "scan/place.html", context)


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
        messages.success(request, f"Put in {amount} × {item}.")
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
        messages.success(request, f"Took {amount} × {item}. {left} left here.")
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

def label_address(request, spot):
    path = reverse("place", args=[spot.pk])
    return request.build_absolute_uri(path) if settings.DEBUG else f"{settings.PUBLIC_URL}{path}"


@needs("locations.manage")
@require_safe
def labels(request):
    """A printable sheet of QR labels for chosen locations, one room, or everything."""
    spots = Location.objects.active()
    if numbers := [int(n) for n in request.GET.getlist("n") if n.isascii() and n.isdigit() and len(n) < 10]:
        spots = spots.filter(pk__in=numbers)
    elif room := request.GET.get("room"):
        spots = spots.filter(room=room)
    sheet = [{"place": s, "qr": segno.make(label_address(request, s), error="m", micro=False).svg_inline(
        border=2, dark="#000", omitsize=True)} for s in spots.order_by("pk")[:300]]
    return render(request, "scan/labels.html", {"sheet": sheet, "section": "locations"})


@needs("locations.manage")
def add_numbered(request):
    form = NumberedForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            made = services.add_numbered(request.actor, **form.cleaned_data)
        except ValidationError as exc:
            apply_errors(form, exc)
        else:
            messages.success(request, f"Added {len(made)}. Print these labels and stick them on.")
            return redirect(f"{reverse('labels')}?{'&'.join(f'n={s.pk}' for s in made)}")
    names = Location.objects.order_by("room").values_list("room", flat=True).distinct()
    return render(request, "scan/add_numbered.html", {"form": form, "room_names": names, "section": "locations"})
