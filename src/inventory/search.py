"""Finding items. Every word must match somewhere on the item."""
from django.db.models import Case, Exists, F, IntegerField, OuterRef, Q, Value, When
from django.db.models.functions import Lower

from .models import Item, Loan, Stock

TEXT_FIELDS = ["name", "manufacturer", "model_number", "part_number", "serial_number", "extra_text",
               "group__name", "group__category__name"]
SORTS = {
    "name": [Lower("name")],
    "category": [Lower("group__category__name"), Lower("group__name"), Lower("name")],
    "quantity": [F("total"), Lower("name")],
    "updated": [F("updated_at")],
    "added": [F("created_at")],
}


def find_items(*, text="", category=None, kind=None, group=None, location=None, room="", stock="", archived=False):
    items = Item.objects.filter(is_archived=archived).select_related("group__category", "type")
    for word in text.split()[:8]:
        match = Q()
        for field in TEXT_FIELDS:
            match |= Q(**{f"{field}__icontains": word})
        here = Stock.objects.filter(item=OuterRef("pk")).filter(
            Q(location__room__icontains=word) | Q(location__spot__icontains=word))
        items = items.filter(match | Exists(here))
    if category:
        items = items.filter(group__category=category)
    if kind:
        items = items.filter(type=kind)
    if group:
        items = items.filter(group=group)
    if location or room:
        where = {"location": location} if location else {"location__room": room}
        items = items.filter(Exists(Stock.objects.filter(item=OuterRef("pk"), **where)))
    items = items.with_totals()
    if stock == "in":
        items = items.filter(total__gt=0)
    elif stock == "out":
        items = items.filter(total=0)
    elif stock == "lent":
        items = items.filter(Exists(Loan.objects.open().filter(item=OuterRef("pk"))))
    elif stock == "low":
        items = items.low_stock()
    return items


def sort_items(items, sort="", text=""):
    """`sort` is a key from SORTS, with a leading “-” for descending."""
    key, descending = sort.lstrip("-"), sort.startswith("-")
    if key in SORTS:
        # Only the first column changes direction; the rest are tie-breakers.
        first, *rest = SORTS[key]
        return items.order_by(first.desc() if descending else first.asc(), *rest, "id")
    if text.strip():
        first = text.split()[0]
        rank = Case(When(name__istartswith=text.strip(), then=Value(0)),
                    When(name__icontains=text.strip(), then=Value(1)),
                    When(name__icontains=first, then=Value(2)),
                    default=Value(3), output_field=IntegerField())
        return items.order_by(rank, Lower("name"), "id")
    return items.order_by(Lower("name"), "id")
