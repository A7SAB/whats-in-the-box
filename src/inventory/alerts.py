"""What runs low, and what else needs attention. Nothing here changes anything."""
from dataclasses import dataclass
from datetime import date, timedelta

from django.db.models import Exists, OuterRef, Q
from django.utils import timezone

from .models import Attribute, CategoryField, Item, Location, Product, ProductAttribute, Stock, Variant

REFILL, BUY = "refill", "buy"


@dataclass
class Alert:
    product: Product
    left: int
    at: int | None  # None: it is only followed by a label
    kind: str = BUY  # or REFILL: there is more somewhere else
    variant: Variant | None = None
    place: Location | None = None
    none: bool = False  # there is nothing left at all

    def __str__(self):
        return f"{self.product}, {self.variant}" if self.variant else str(self.product)


def inside(place):
    """Which stock is in a place, or in anything inside it."""
    where = Q(location=place)
    if not place.spot:
        return where | Q(location__room=place.room)
    if not place.cabinet:
        return where | Q(location__room=place.room, location__cabinet=place.spot)
    return where


def find_alerts(products=None):
    """Everything that runs low, the emptiest first."""
    items = Item.objects.active().filter(product=OuterRef("pk"))
    wanted = Product.objects.filter(Exists(items), alert_on=True, category__is_archived=False).filter(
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
    found = [alert for product in wanted.values() for alert in _alerts(product, records.get(product.pk, []), rows)]
    return sorted(found, key=lambda a: (not a.none, a.left, str(a).lower()))


def _alerts(product, records, rows):
    if product.by_label:
        return _by_label(product, records)

    def left(chosen, places=None):
        """How many count: not the ones whose label says that they don't, such as “used”."""
        return sum(quantity for r in chosen if (product.condition(r["condition"]) or {"counts": True})["counts"]
                   for place, quantity in rows.get(r["pk"], []) if places is None or place in places)

    def nothing(chosen):
        return not any(rows.get(r["pk"]) for r in chosen)

    if product.alert_scope == Product.Scope.VERSION and product.variants.all():
        found = []
        for variant in product.variants.all():
            at = product.low_stock_at if variant.low_stock_at is None else variant.low_stock_at
            mine = [r for r in records if r["variant"] == variant.pk]
            if variant.is_archived or variant.alert_on is False or at is None or not mine:
                continue
            if (n := left(mine)) <= at:
                found.append(Alert(product, n, at, variant=variant, none=nothing(mine)))
        return found
    at = product.low_stock_at
    if at is None:
        return []
    total = left(records)
    if product.alert_scope == Product.Scope.PLACE and product.alert_place:
        places = set(Stock.objects.filter(inside(product.alert_place), item__product=product)
                     .values_list("location", flat=True))
        here = left(records, places)
        if here <= at:
            return [Alert(product, here, at, kind=REFILL if total > at else BUY, place=product.alert_place,
                          none=nothing(records))]
        return []
    return [Alert(product, total, at, none=nothing(records))] if total <= at else []


def _by_label(product, records):
    """Each amount has one label, which says by itself whether it is low."""
    found, variants = [], {v.pk: v for v in product.variants.all()}
    groups = {}
    for record in records:
        groups.setdefault(record["variant"], []).append((product.condition(record["condition"]) or {}).get("meaning", "fine"))
    for key, meanings in groups.items():
        variant = variants.get(key)
        if variant and (variant.is_archived or variant.alert_on is False) or "fine" in meanings:
            continue
        none = "low" not in meanings
        found.append(Alert(product, 0 if none else 1, None, variant=variant, none=none))
    return found


@dataclass
class DateAlert:
    item: Item
    label: str
    day: date

    @property
    def is_past(self):
        return self.day < timezone.localdate()


def find_dates():
    """Dates that come near, or have passed: batches, details of a category, and attributes."""
    today, found = timezone.localdate(), []
    # What was used up or given away doesn't need a warning any more.
    items = Item.objects.active().with_product().filter(Exists(Stock.objects.filter(item=OuterRef("pk"), quantity__gt=0))
                                                        | Q(loans__returned_at=None, loans__for_good=False,
                                                            loans__isnull=False)).distinct()

    def look(item, label, day, days):
        try:
            day = date.fromisoformat(day) if isinstance(day, str) else day
        except ValueError:  # typed before the detail became a date
            return
        if day and day <= today + timedelta(days=days):
            found.append(DateAlert(item, label, day))

    for item in items.filter(expires__isnull=False, product__expiry_days__isnull=False):
        look(item, "Expires", item.expires, item.product.expiry_days)
    for field in CategoryField.objects.filter(kind="date", warn_days__isnull=False):
        for item in items.filter(product__category=field.category_id, extra__has_key=field.key):
            look(item, field.label, item.extra[field.key], field.warn_days)
    for own in ProductAttribute.objects.filter(attribute__kind=Attribute.Kind.DATE, warn_days__isnull=False, is_off=False) \
            .select_related("attribute"):
        mine = items.filter(product=own.product_id)
        if own.level == ProductAttribute.Level.ITEM:
            if first := mine.first():
                look(first, own.label, own.value, own.warn_days)
        elif own.level == ProductAttribute.Level.PIECE:
            for item in mine.filter(extra__has_key=own.key):
                look(item, own.label, item.extra[own.key], own.warn_days)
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
    products = {p.pk: [c["id"] for c in p.conditions if c["stops"]] for p in Product.objects.exclude(conditions=[])}
    where = Q(pk__in=[])
    for pk, keys in products.items():
        if keys:
            where |= Q(product=pk, condition__in=keys)
    return list(Item.objects.active().with_product().filter(where).order_by("product__name", "number"))
