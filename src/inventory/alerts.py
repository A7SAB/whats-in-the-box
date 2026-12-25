"""What runs low, and what else needs attention. Nothing here changes anything."""
from dataclasses import dataclass
from datetime import date, timedelta

from django.db.models import Exists, OuterRef, Q
from django.utils import timezone

from .models import Attribute, CategoryField, Item, Loan, Location, Product, ProductAttribute, Stock, Variant

REFILL, BUY = "refill", "buy"


@dataclass
class Alert:
    product: Product
    left: int
    at: int | None  # None: it is only followed by a label
    kind: str = BUY  # or REFILL: there is more somewhere else
    variant: Variant | None = None
    place: Location | None = None
    none: bool = False  # there is nothing left at all, also not in use
    label: str = ""  # what it says, when it is only followed by a label

    def __str__(self):
        return f"{self.product}, {self.variant}" if self.variant else str(self.product)


def places_in(place):
    """The place itself, and everything inside it."""
    where = Q(pk=place.pk)
    if not place.spot:
        where |= Q(room=place.room)
    elif not place.cabinet:
        where |= Q(room=place.room, cabinet=place.spot)
    return Location.objects.filter(where)


def inside(place):
    """Which stock is in a place, or in anything inside it."""
    return Q(location__in=places_in(place))


def at_hand():
    """For items: something of it is in stock, or in use and coming back."""
    return Exists(Stock.objects.filter(item=OuterRef("pk"), quantity__gt=0)) \
        | Exists(Loan.objects.in_use().filter(item=OuterRef("pk")))


def find_alerts(products=None):
    """Everything that runs low, the emptiest first."""
    items = Item.objects.active().filter(product=OuterRef("pk"))
    wanted = Product.objects.filter(Exists(items), Q(alert_on=True) | Q(variants__alert_on=True),
                                    category__is_archived=False).filter(
        Q(low_stock_at__isnull=False) | Q(variants__low_stock_at__isnull=False) | Q(tracking=Product.Follow.LABEL)) \
        .select_related("category", "alert_place").prefetch_related("variants").distinct()
    if products is not None:
        wanted = wanted.filter(pk__in=products)
    wanted = {product.pk: product for product in wanted}
    records, rows = {}, {}
    for item in Item.objects.active().filter(product__in=wanted, owner_name="").values("pk", "product", "variant", "condition"):
        records.setdefault(item["product"], []).append(item)
    for item, place, quantity in Stock.objects.filter(
            item__product__in=wanted, item__is_archived=False, item__owner_name="", quantity__gt=0) \
            .values_list("item", "location", "quantity"):
        rows.setdefault(item, []).append((place, quantity))
    lent = set(Loan.objects.in_use().filter(item__product__in=wanted).values_list("item", flat=True))
    # Many models can look at the same place.
    places = {place: set(places_in(place).values_list("pk", flat=True)) for place in {
        p.alert_place for p in wanted.values() if p.alert_scope == Product.Scope.PLACE and p.alert_place}}
    found = [alert for product in wanted.values()
             for alert in _alerts(product, records.get(product.pk, []), rows, lent, places)]
    return sorted(found, key=lambda a: (not a.none, a.left, str(a).lower()))


def _alerts(product, records, rows, lent, inner):
    if product.by_label:
        return _by_label(product, records)

    def left(chosen, places=None):
        """How many count: not the ones whose label says that they don't, such as “used”."""
        return sum(quantity for r in chosen if (product.condition(r["condition"]) or {"counts": True})["counts"]
                   for place, quantity in rows.get(r["pk"], []) if places is None or place in places)

    def nothing(chosen):
        return not any(rows.get(r["pk"]) or r["pk"] in lent for r in chosen)

    if product.alert_scope == Product.Scope.VERSION and product.variants.all():
        found = []
        for variant in product.variants.all():
            at = product.low_stock_at if variant.low_stock_at is None else variant.low_stock_at
            mine = [r for r in records if r["variant"] == variant.pk]
            if not _is_on(product, variant) or at is None or not mine:
                continue
            if (n := left(mine)) <= at:
                found.append(Alert(product, n, at, variant=variant, none=nothing(mine)))
        return found
    at = product.low_stock_at
    if at is None or not product.alert_on:
        return []
    total = left(records)
    if product.alert_scope == Product.Scope.PLACE and product.alert_place:
        here = left(records, inner[product.alert_place])
        if here <= at:
            return [Alert(product, here, at, kind=REFILL if total > at else BUY, place=product.alert_place,
                          none=nothing(records))]
        return []
    return [Alert(product, total, at, none=nothing(records))] if total <= at else []


def _is_on(product, variant):
    """Whether it may give an alert. A version can have its own answer."""
    if variant is None or variant.alert_on is None:
        return product.alert_on and not (variant and variant.is_archived)
    return variant.alert_on and not variant.is_archived


def _by_label(product, records):
    """Each amount has one label, which says by itself whether it is low."""
    found, variants = [], {v.pk: v for v in product.variants.all()}
    groups = {}
    for record in records:
        label = product.condition(record["condition"]) or {"meaning": "fine"}
        groups.setdefault(record["variant"], {})[label["meaning"]] = label
    for key, labels in groups.items():
        variant = variants.get(key)
        if not _is_on(product, variant) or "fine" in labels:
            continue
        none = "low" not in labels
        found.append(Alert(product, 0 if none else 1, None, variant=variant, none=none,
                           label=labels["none" if none else "low"]["name"]))
    return found


def find_gone(alerts):
    """What ran out without a number to warn at, so that it isn't in `alerts`. As alerts too."""
    known = {(a.product.pk, a.variant and a.variant.pk) for a in alerts} | {a.product.pk for a in alerts if not a.variant}
    items = Item.objects.listed().filter(owner_name="", product__category__is_archived=False).order_by()
    pairs = set(items.filter(~at_hand()).exclude(product__tracking=Product.Follow.LABEL)
                .values_list("product", "variant").distinct())
    if not pairs:
        return []
    left = set(items.filter(at_hand(), product__in={pk for pk, _ in pairs}).values_list("product", "variant").distinct())
    products = Product.objects.select_related("category").prefetch_related("variants").in_bulk({pk for pk, _ in pairs})
    found = {}
    for pk, key in pairs:
        product, variant = products[pk], None
        if product.alert_scope == Product.Scope.VERSION and key:
            variant = next(v for v in product.variants.all() if v.pk == key)
            is_left = (pk, key) in left
        else:
            is_left = any(other == pk for other, _ in left)
        name = (pk, variant and variant.pk)
        if not is_left and _is_on(product, variant) and not known & {pk, name}:
            found[name] = Alert(product, 0, None, variant=variant, none=True)
    return sorted(found.values(), key=lambda a: str(a).lower())


@dataclass
class DateAlert:
    item: Item
    label: str
    day: date
    shared: bool = False  # it is about the whole model, and `item` is only one of it

    @property
    def is_past(self):
        return self.day < timezone.localdate()


def find_dates():
    """Dates that come near, or have passed: batches, details of a category, and attributes."""
    today, found = timezone.localdate(), []
    # What was used up or given away doesn't need a warning any more.
    items = Item.objects.active().with_product().filter(at_hand())

    def look(item, label, day, days, shared=False):
        try:
            day = date.fromisoformat(day) if isinstance(day, str) else day
        except ValueError:  # typed before the detail became a date
            return
        if day and day <= today + timedelta(days=days):
            found.append(DateAlert(item, label, day, shared))

    for item in items.filter(expires__isnull=False, product__expiry_days__isnull=False):
        look(item, "Expires", item.expires, item.product.expiry_days)
    for field in CategoryField.objects.filter(kind="date", warn_days__isnull=False):
        for item in items.filter(product__category=field.category_id, extra__has_key=field.key):
            look(item, field.label, item.extra[field.key], field.warn_days)
    single, shared = {}, {}
    for own in ProductAttribute.objects.filter(attribute__kind=Attribute.Kind.DATE, warn_days__isnull=False, is_off=False) \
            .select_related("attribute"):
        if own.level == ProductAttribute.Level.PIECE:
            single.setdefault(own.key, {})[own.product_id] = own
        elif own.level == ProductAttribute.Level.ITEM and own.value:
            shared.setdefault(own.product_id, []).append(own)
    for key, owners in single.items():
        for item in items.filter(product__in=owners, extra__has_key=key):
            look(item, owners[item.product_id].label, item.extra[key], owners[item.product_id].warn_days)
    if shared:
        for item in items.filter(product__in=shared).order_by("product_id", "pk").distinct("product_id"):
            for own in shared[item.product_id]:
                look(item, own.label, own.value, own.warn_days, shared=True)
    return sorted(found, key=lambda a: (a.day, str(a.item).lower()))


def find_unchecked():
    """What nobody checked for longer than its model allows, the longest ago first."""
    now, found = timezone.now(), []
    for item in Item.objects.active().with_product().filter(product__check_days__isnull=False) \
            .filter(Exists(Stock.objects.filter(item=OuterRef("pk"), quantity__gt=0))):
        item.last_checked = item.checked_at or item.created_at
        if item.last_checked < now - timedelta(days=item.product.check_days):
            found.append(item)
    return sorted(found, key=lambda item: item.last_checked)


def find_stopped():
    """What people can't take because of its condition, such as “To be repaired”."""
    stops = {pk: {c["id"] for c in conditions if c["stops"]}
             for pk, conditions in Product.objects.exclude(conditions=[]).values_list("pk", "conditions")}
    items = Item.objects.active().with_product().filter(
        at_hand(), product__in=[pk for pk, keys in stops.items() if keys], condition__in=set().union(*stops.values()))
    return [item for item in items.order_by("product__name", "number") if item.condition in stops[item.product_id]]
