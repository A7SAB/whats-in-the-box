"""Finding items and models. Every word must match somewhere, and every filter must hold."""
from django.db.models import (
    Case,
    Count,
    Exists,
    F,
    IntegerField,
    Max,
    OuterRef,
    Prefetch,
    Q,
    Subquery,
    Sum,
    Value,
    When,
)
from django.db.models.functions import Coalesce, Lower

from .models import Item, Loan, Need, Product, Stock

MODEL_TEXT = ["name", "manufacturer", "model_number", "part_number", "description", "attribute_text", "category__name"]
ITEM_TEXT = ["serial_number", "extra_text", "notes", "owner_name"]
SORTS = {
    "name": [Lower("name")],
    "category": [Lower("category__name"), Lower("name")],
    "quantity": [F("total"), Lower("name")],
    "updated": [F("changed")],
}


def _contains(fields, word, prefix=""):
    match = Q()
    for field in fields:
        match |= Q(**{f"{prefix}{field}__icontains": word})
    return match


def find_items(*, text="", category=None, brand="", model=None, group=None, location=None, room="", cabinet="",
               stock="", serial="", archived=False, with_given=False):
    """The pieces and counted amounts that match. All filters can be combined.

    What was given out for good isn't listed any more, unless `with_given` or `stock` asks for it.
    """
    items = Item.objects.filter(is_archived=archived).with_product()
    if stock == "given":
        items = items.filter(Exists(Loan.objects.given().filter(item=OuterRef("pk"))))
    elif not archived and not with_given:
        items = items.exclude(pk__in=Item.objects.given_out().order_by().values("pk"))
    for word in text.split()[:8]:
        here = Stock.objects.filter(item=OuterRef("pk")).filter(
            _contains(["room", "cabinet", "spot"], word, "location__"))
        grouped = Item.groups.through.objects.filter(item=OuterRef("pk"), group__name__icontains=word)
        items = items.filter(_contains(MODEL_TEXT, word, "product__") | _contains(ITEM_TEXT, word)
                             | Exists(here) | Exists(grouped))
    if category:
        items = items.filter(product__category=category)
    if brand:
        items = items.filter(product__manufacturer__iexact=brand)
    if model:
        items = items.filter(product=model)
    if group:
        items = items.filter(Exists(Item.groups.through.objects.filter(item=OuterRef("pk"), group=group)))
    if location or room:
        where = Q(location=location) if location else Q(location__room=room)
        if cabinet and not location:  # the cabinet itself, and everything in it
            where &= Q(location__cabinet=cabinet) | Q(location__cabinet="", location__spot=cabinet)
        items = items.filter(Exists(Stock.objects.filter(where, item=OuterRef("pk"))))
    if serial == "missing":
        # Only where there should be one: not for cables and pens.
        items = items.filter(serial_number="").filter(
            Q(number__isnull=False) | ~Q(product__category__serial_numbers=Need.HIDDEN))
    elif serial == "known":
        items = items.exclude(serial_number="")
    items = items.with_totals()
    if stock == "in":
        items = items.filter(total__gt=0)
    elif stock == "out":
        items = items.filter(total=0)
    elif stock == "lent":
        items = items.filter(Exists(Loan.objects.in_use().filter(item=OuterRef("pk"))))
    elif stock == "low":  # a warning belongs to the model as a whole
        items = items.filter(product__in=Product.objects.low_stock().values("pk"))
    return items


def find_models(**filters):
    """One row for each model with something that matches.

    `total` and `records` count what matches, `whole` and `everything` count all that the model has.
    What belongs to a person isn't in `total` and `whole`, because it isn't the company's.
    `changed` is the latest change to the model or to anything in it.
    """
    items = find_items(**filters)
    matching = Item.objects.filter(pk__in=items.order_by().values("pk"))
    has_match = Exists(matching.filter(product=OuterRef("pk")))
    wanted = has_match
    piece_filters = ("group", "location", "room", "serial", "archived")
    if not any(filters.get(name) for name in piece_filters) and filters.get("stock") in (None, "", "out", "low"):
        wanted = has_match | Q(pk__in=_empty_models(filters).values("pk"))

    def summed(rows):
        return Coalesce(Subquery(rows.order_by().values("item__product").annotate(n=Sum("quantity")).values("n")), Value(0))

    stock = Stock.objects.filter(item__product=OuterRef("pk"), item__owner_name="")
    per_model = matching.filter(product=OuterRef("pk")).order_by().values("product")
    return Product.objects.filter(wanted).select_related("category").annotate(
        total=summed(stock.filter(item__in=matching)),
        whole=summed(stock.filter(item__is_archived=False)),
        records=Coalesce(Subquery(per_model.annotate(n=Count("pk")).values("n")), Value(0)),
        everything=Coalesce(Subquery(Item.objects.filter(product=OuterRef("pk")).order_by().values("product")
                                     .annotate(n=Count("pk")).values("n")), Value(0)),
        changed=Coalesce(Subquery(per_model.annotate(n=Max("updated_at")).values("n")), F("updated_at")))


def _empty_models(filters):
    """Models that have no pieces yet still show, with 0. When looking for what runs low, so do
    those whose every piece was given out."""
    mine = Item.objects.filter(product=OuterRef("pk"))
    models = Product.objects.current().filter(~Exists(mine.listed())) if filters.get("stock") == "low" \
        else Product.objects.filter(~Exists(mine))
    for word in filters.get("text", "").split()[:8]:
        models = models.filter(_contains(MODEL_TEXT, word))
    if filters.get("category"):
        models = models.filter(category=filters["category"])
    if filters.get("brand"):
        models = models.filter(manufacturer__iexact=filters["brand"])
    if filters.get("model"):
        models = models.filter(pk=filters["model"])
    if filters.get("stock") == "low":
        models = models.filter(pk__in=Product.objects.low_stock().order_by().values("pk"))
    return models


def with_pieces(models, filters):
    """Fetch the matching pieces with their places and loans, as `shown` on every model."""
    return models.prefetch_related(Prefetch("items", find_items(**filters).order_by("number", "pk").prefetch_related(
        "stock__location", "groups", Prefetch("loans", Loan.objects.open().select_related("holder"),
                                             to_attr="open_loans")), to_attr="shown"))


def _by_relevance(rows, text, prefix=""):
    first = text.split()[0]
    return rows.order_by(Case(
        When(**{f"{prefix}name__istartswith": text.strip()}, then=Value(0)),
        When(**{f"{prefix}name__icontains": text.strip()}, then=Value(1)),
        When(**{f"{prefix}name__icontains": first}, then=Value(2)),
        default=Value(3), output_field=IntegerField()), Lower(f"{prefix}name"), "number" if prefix else "id", "id")


def sort_items(items, text=""):
    return _by_relevance(items, text, "product__") if text.strip() else \
        items.order_by(Lower("product__name"), "product", "number", "id")


def sort_models(models, sort="", text=""):
    """`sort` is a key from SORTS, with a leading “-” for descending."""
    key, descending = sort.lstrip("-"), sort.startswith("-")
    if key in SORTS:
        # Only the first column changes direction; the rest are tie-breakers.
        first, *rest = SORTS[key]
        return models.order_by(first.desc() if descending else first.asc(), *rest, "id")
    return _by_relevance(models, text) if text.strip() else models.order_by(Lower("name"), "id")
