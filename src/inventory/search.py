"""Finding items and models. Every word must match somewhere, and every filter must hold."""
from dataclasses import dataclass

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
from django.db.models.fields.json import KeyTextTransform
from django.db.models.functions import Coalesce, Lower
from django.urls import reverse

from .alerts import at_hand, find_alerts
from .models import Attribute, Item, Loan, Need, Product, ProductAttribute, Stock, Variant, show_value
from .places import natural

MODEL_TEXT = ["name", "manufacturer", "model_number", "part_number", "description", "attribute_text", "category__name"]
ITEM_TEXT = ["serial_number", "extra_text", "variant__name", "notes",
             "owner_name", "owner__full_name", "owner__username"]  # the name it was registered under can be an old one
CANT_USE = ":stops"  # the filter for every condition label that stops people from taking
# With one of these, only what is really there can match.
PIECE_FILTERS = ("group", "location", "room", "serial", "condition", "attribute", "archived")
MAX_LINES = 12  # kinds of one item in the catalogue
MAX_VALUES = 100  # of one attribute, in the filter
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
               stock="", serial="", condition="", attribute="", archived=False, with_given=False, alerts=None):
    """The pieces and counted amounts that match. All filters can be combined.

    What was given out for good isn't listed any more, unless `with_given` or `stock` asks for it.
    `condition` is the name of a label or CANT_USE, `attribute` is like “a3:Green”. `alerts` is what
    `find_alerts` gave, for a page that has asked already.
    """
    if stock == "never":
        return Item.objects.none()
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
    if condition:
        items = items.filter(_has_label(condition))
    if attribute:
        items = items.filter(_has_value(attribute))
    items = items.with_totals()
    if stock == "in":
        items = items.filter(total__gt=0)
    elif stock == "out":
        items = items.filter(_none_like_it(), total=0, owner_name="")  # one's own thing is with them
    elif stock == "lent":
        items = items.filter(Exists(Loan.objects.in_use().filter(item=OuterRef("pk"))))
    elif stock == "low":  # a warning is about the whole model, or about one version
        alerts = find_alerts() if alerts is None else alerts
        items = items.filter(Q(product__in={a.product.pk for a in alerts if not a.variant})
                             | Q(variant__in={a.variant.pk for a in alerts if a.variant}))
    return items


def _none_like_it():
    """Not an amount that is at zero because all of it got another condition label or batch."""
    others = Stock.objects.filter(item__product=OuterRef("product"), item__number=None, item__is_archived=False,
                                  item__owner_name="", quantity__gt=0)
    return Q(number__isnull=False) | ~(
        Exists(others.filter(item__variant=OuterRef("variant"))) | Q(variant=None) & Exists(others.filter(item__variant=None)))


def _has_label(name):
    """Every model has its own labels, so the same name can have another id in each."""
    wanted = [{"stops": True}] if name == CANT_USE else [{"name": name}]
    ids = {}
    for pk, conditions in Product.objects.filter(conditions__contains=wanted).values_list("pk", "conditions"):
        for label in conditions:
            if label["stops"] if name == CANT_USE else label["name"] == name:
                ids.setdefault((label["id"], label["meaning"]), []).append(pk)
    match = Q(pk__in=[])
    for (key, meaning), products in ids.items():
        # A counted amount that went to zero still remembers its last label.
        match |= Q(condition=key, product__in=products) & (Q() if meaning == "none" else Q(at_hand()))
    return match


def _has_value(attribute):
    """“a3:Green”, wherever it is kept: the version, the piece, or the model."""
    key, value = attribute.split(":", 1)
    shared = ProductAttribute.objects.filter(product=OuterRef("product"), attribute=int(key[1:]), is_off=False,
                                             level=ProductAttribute.Level.ITEM, value__iexact=value)
    return Q(**{f"variant__values__{key}__iexact": value}) | Q(**{f"extra__{key}__iexact": value}) | Exists(shared)


def find_models(*, with_new=False, **filters):
    """One row for each model with something that matches.

    A model that nothing was ever added to is left out, unless `with_new` or `stock="never"` asks for it.
    `total` and `records` count what matches, `whole` and `everything` count all that the model has.
    What belongs to a person isn't in `total` and `whole`, because it isn't the company's.
    `changed` is the latest change to the model or to anything in it.
    """
    if filters.get("stock") == "low" and filters.get("alerts") is None:
        filters["alerts"] = find_alerts()
    items = find_items(**filters)
    matching = Item.objects.filter(pk__in=items.order_by().values("pk"))
    has_match = Exists(matching.filter(product=OuterRef("pk")))
    wanted = has_match
    if not any(filters.get(name) for name in PIECE_FILTERS) and (with_new or filters.get("stock") in ("never", "low")):
        wanted = has_match | Q(pk__in=models_without(filters).values("pk"))

    def summed(rows):
        return Coalesce(Subquery(rows.order_by().values("item__product").annotate(n=Sum("quantity")).values("n")), Value(0))

    stock = Stock.objects.filter(item__product=OuterRef("pk"), item__owner_name="")
    per_model = matching.filter(product=OuterRef("pk")).order_by().values("product")
    return Product.objects.filter(wanted).select_related("category").annotate(
        total=summed(stock.filter(item__in=matching)),
        whole=summed(stock.filter(item__is_archived=False)),
        lent=summed(Loan.objects.in_use().filter(item__product=OuterRef("pk"), item__owner_name="",
                                                 item__is_archived=False)),
        records=Coalesce(Subquery(per_model.annotate(n=Count("pk")).values("n")), Value(0)),
        everything=Coalesce(Subquery(Item.objects.filter(product=OuterRef("pk")).order_by().values("product")
                                     .annotate(n=Count("pk")).values("n")), Value(0)),
        changed=Coalesce(Subquery(per_model.annotate(n=Max("updated_at")).values("n")), F("updated_at")))


def models_without(filters):
    """Models that match but have nothing to show for it: nothing was ever added. When looking for what
    runs low, the ones whose every piece was given out."""
    mine = Item.objects.filter(product=OuterRef("pk"))
    if filters.get("stock") == "low":
        models = Product.objects.filter(Exists(mine.active()), ~Exists(mine.listed()),
                                        pk__in={a.product.pk for a in filters["alerts"]})
    else:
        models = Product.objects.filter(~Exists(mine))
    for word in filters.get("text", "").split()[:8]:
        models = models.filter(_contains(MODEL_TEXT, word))
    if filters.get("category"):
        models = models.filter(category=filters["category"])
    if filters.get("brand"):
        models = models.filter(manufacturer__iexact=filters["brand"])
    if filters.get("model"):
        models = models.filter(pk=filters["model"])
    return models


def with_pieces(models, filters):
    """Fetch the matching pieces with their places and loans, as `shown` on every model."""
    pieces = find_items(**filters).order_by("number", "pk").prefetch_related("stock__location", "groups", Prefetch(
        "loans", Loan.objects.open().select_related("holder"), to_attr="open_loans"))
    return models.prefetch_related("attributes__attribute", Prefetch("items", pieces, to_attr="shown"))


# --- What the filters offer ---------------------------------------------------------

def condition_choices(category=None):
    """The names of the condition labels that something has now, and whether one of them stops taking."""
    items = Item.objects.listed().exclude(condition="")
    if category:
        items = items.filter(product__category=category)
    names, stops = set(), False
    for key, labels in items.order_by().values_list("condition", "product__conditions").distinct():
        for label in labels:
            if label["id"] == key:
                names.add(label["name"])
                stops = stops or label["stops"]
    return {"names": sorted(names, key=str.lower), "stops": stops}


def attribute_choices(category=None, chosen=""):
    """{attribute: [(filter, value)]} with the values that exist. Not those where nearly each has its own."""
    here = Item.objects.listed()
    uses = ProductAttribute.objects.filter(Exists(here.filter(product=OuterRef("product"))), is_off=False)
    versions = Variant.objects.filter(Exists(here.filter(variant=OuterRef("pk"))))
    if category:
        uses, versions, here = uses.filter(product__category=category), versions.filter(product__category=category), \
            here.filter(product__category=category)
    attributes, found = {}, {}
    Kind, Level = Attribute.Kind, ProductAttribute.Level

    def add(pk, value):
        if value and pk in attributes:
            found.setdefault(pk, {}).setdefault(value.casefold(), value)

    rows = list(uses.order_by().values_list("attribute", "attribute__label", "attribute__kind", "level", "value").distinct())
    attributes = {pk: (label, kind) for pk, label, kind, _, _ in rows}
    for pk, _, _, _, value in rows:
        add(pk, value)
    if any(level == Level.VERSION for _, _, _, level, _ in rows):
        for values in versions.order_by().values_list("values", flat=True).distinct():
            for key, value in values.items():
                add(int(key[1:]), value)
    # What people type for single pieces is found by searching; a list of it would have no end.
    pieces = [pk for pk, _, kind, level, _ in rows if level == Level.PIECE and kind in (Kind.CHOICE, Kind.COLOUR, Kind.YESNO)]
    if pieces:
        for values in here.filter(extra__has_any_keys=[f"a{pk}" for pk in pieces]).order_by() \
                .values_list(*[KeyTextTransform(f"a{pk}", "extra") for pk in pieces]).distinct():
            for pk, value in zip(pieces, values, strict=True):
                add(pk, value)
    offered = {}
    for pk, (label, kind) in sorted(attributes.items(), key=lambda row: row[1][0].lower()):
        rows = [(f"a{pk}:{value}", show_value(kind, value)) for _, value in sorted(found.get(pk, {}).items())]
        rows = [row for row in rows if len(rows) <= MAX_VALUES or row[0] == chosen]
        if rows:
            offered[label] = rows
    return offered


# --- What a row says ----------------------------------------------------------------

def condition_now(item):
    """The condition label that fits what is there, or nothing. Needs `stock` and `open_loans`.

    A counted thing that is at zero isn't “Unused” any more: it gets the label for “we don't have this”, if there is one.
    """
    here = any(s.quantity for s in item.stock.all()) or any(not loan.for_good for loan in item.open_loans)
    if not here and not item.is_piece and not item.product.by_label and not item.is_personal:
        return item.product.condition(item.product.first_condition("none"))
    return item.condition_label


def none_label(product):
    return (product.condition(product.first_condition("none")) or {"name": "We don't have this"})["name"]


def facts_of(product, variant):
    """[(“Length”, “1m”)]: what makes this one different. What is always asked is there too when nobody knows it."""
    values = variant.values if variant else {}
    return [(own.label, own.show(values.get(own.key) or "")) for own in product.own_attributes("version")
            if values.get(own.key) or own.required]


@dataclass
class Line:
    """One kind of an item in the catalogue, such as the black ones of 1m. `shown` is for `model_places`."""

    facts: list
    shown: list
    url: str
    alert: object = None
    none: str = ""

    @property
    def name(self):
        return ", ".join(value or "not known" for _, value in self.facts) or "no details"

    @property
    def ids(self):
        return ",".join(str(item.pk) for item in self.shown)

    @property
    def total(self):
        return sum(item.amount for item in self.shown if not item.is_personal)

    @property
    def label(self):
        return ", ".join(dict.fromkeys(item.now["name"] for item in self.shown if item.now))

    @property
    def specials(self):
        """How some of these are, when that isn't as usual. With only a label, that label says it."""
        return [] if self.shown[0].product.by_label else list(dict.fromkeys(
            item.special["name"] for item in self.shown if item.special and item.amount))


def _add_lines(model, alerts):
    """Things with the same name that differ in something are each on a line of their own, which says in what."""
    model.lines, model.more_lines, kinds = [], 0, {}
    if not model.own_attributes("version"):
        return
    for item in model.shown:
        kinds.setdefault(item.variant, []).append(item)
    low = {alert.variant: alert for alert in alerts if alert.variant and not alert.none}
    lines = [Line(facts_of(model, variant), items,
                  reverse("item", args=[items[0].pk]) if len(items) == 1 else reverse("model", args=[model.pk]),
                  low.get(variant), none_label(model)) for variant, items in kinds.items()]
    lines.sort(key=lambda line: natural(line.name))
    model.lines, model.more_lines = lines[:MAX_LINES], max(0, len(lines) - MAX_LINES)


def add_facts(models, alerts):
    """Say in a few words what is special about each model of `with_pieces`: its versions, conditions and warnings."""
    warnings = {}
    for alert in alerts:
        warnings.setdefault(alert.product.pk, []).append(alert)
    for model in models:
        records = [i for i in model.shown if not i.is_personal]
        model.gone = none_label(model) if records and not (model.whole or model.lent) else ""
        model.low = [a for a in warnings.get(model.pk, []) if not a.none]
        ordinary, special = model.first_condition(), {}
        versions, labels = {}, {}
        for item in model.shown:
            label = item.now = condition_now(item)
            item.amount = sum(s.quantity for s in item.stock.all())
            item.special = label if label and label["id"] != ordinary and label["meaning"] != "none" else None
            around = item.amount + sum(loan.quantity for loan in item.open_loans if not loan.for_good)
            if item.is_personal:
                continue
            if item.special and around and not model.by_label:
                special[label["name"]] = special.get(label["name"], 0) + around
            if item.variant_id:
                versions[item.variant.name] = versions.get(item.variant.name, False) or bool(around)
            if model.by_label and label:
                labels.setdefault(label["name"], label)
        model.label = next(iter(labels.values())) if len(labels) == 1 else None
        model.specials = list(special.items())
        model.versions = sorted(name for name, here in versions.items() if here)
        model.missing = sorted(name for name, here in versions.items() if not here)
        model.missing_count = len(model.missing)
        model.same_for_all = [own for own in model.own_attributes("item") if own.value][:4]
        _add_lines(model, warnings.get(model.pk, []))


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
