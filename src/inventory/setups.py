"""The settings of a model: how it is followed, its attributes, versions, condition labels and alerts. And templates.

A “setup” is a dict with all of these settings. A model has its own copy of it, spread over its tables;
a template has one as JSON. `clean_setup` is the only place that decides what a setup may look like, and
`setup_of` and `change_setup` read and write the one of a model. A template is copied into a model when that
is made, and never read again.
"""
import re
from datetime import date

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db import transaction
from django.db.models import Q
from django.utils.text import slugify

from audit.log import diff, record

from . import services
from .models import (
    COLOURS,
    Attribute,
    CategoryField,
    Item,
    Product,
    ProductAttribute,
    Stock,
    Template,
    Variant,
)

# What can be locked, with the name that people see.
PARTS = {"tracking": "How to keep track", "comes_back": "Comes back", "alert": "Low alert", "conditions": "Condition labels",
         "attributes": "Attributes", "batches": "Batches", "check_days": "Regular checks"}
# The shared details that a template may fill in. Never a place, a quantity or a person.
DETAILS = ["name", "manufacturer", "model_number", "part_number", "unit", "description"]
MEANINGS = {"fine": "Fine", "low": "Running low", "none": "We don't have it"}
MAX_ATTRIBUTES, MAX_CONDITIONS, MAX_CHOICES, MAX_VERSIONS = 40, 20, 200, 300
FREE_KINDS = ("text", "choice", "colour")  # these take any value
# For somebody who chooses “only a label” and writes none.
SIMPLE = [{"id": "exists", "name": "Exists", "meaning": "fine", "counts": True, "stops": False},
          {"id": "running-low", "name": "Running low", "meaning": "low", "counts": True, "stops": False},
          {"id": "none", "name": "None", "meaning": "none", "counts": False, "stops": False}]


# --- What a setup may look like -------------------------------------------------

def _days(value, what, most=3650):
    if value in (None, ""):
        return None
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= most:
        raise ValidationError(f"{what} must be a whole number from 0 to {most}.")
    return value


def _text(value, what, most, needed=True):
    value = value.strip() if isinstance(value, str) else ""
    if needed and not value:
        raise ValidationError(f"{what} needs a name.")
    if len(value) > most:
        raise ValidationError(f"{what} can have up to {most} characters.")
    return value


def _rows(value, what, most):
    if not isinstance(value, list) or not all(isinstance(row, dict) for row in value):
        raise ValidationError(f"{what} must be a list.")
    if len(value) > most:
        raise ValidationError(f"You can have up to {most} {what.lower()}.")
    return value


def clean_choices(value):
    """[{"name", "colour"}], without empty ones and doubles. A plain text is fine too."""
    if not isinstance(value, list):
        raise ValidationError("The choices must be a list.")
    found, colours = {}, dict(COLOURS)
    for row in value:
        row = row if isinstance(row, dict) else {"name": row}
        name = _text(row.get("name"), "A choice", 60, needed=False)
        if name:
            colour = row.get("colour")
            found.setdefault(name.casefold(), {"name": name, "colour": colour if colour in colours else ""})
    if len(found) > MAX_CHOICES:
        raise ValidationError(f"You can have up to {MAX_CHOICES} choices.")
    return list(found.values())


def _conditions(value):
    found, names, ids = [], set(), set()
    for row in _rows(value, "Condition labels", MAX_CONDITIONS):
        name = _text(row.get("name"), "A condition label", 40)
        if name.casefold() in names:
            raise ValidationError(f"“{name}” is in the list twice.")
        meaning = row.get("meaning", "fine")
        if meaning not in MEANINGS:
            raise ValidationError(f"Say what “{name}” means: fine, running low, or not here.")
        # The id stays when a label gets another name, so that what has it keeps it.
        key = row.get("id") if isinstance(row.get("id"), str) and re.fullmatch(r"[\w-]{1,40}", row["id"]) else ""
        start = key or slugify(name, allow_unicode=True)[:34] or "label"
        key, n = start, 2
        while key in ids:
            key, n = f"{start[:34]}-{n}", n + 1
        names.add(name.casefold())
        ids.add(key)
        found.append({"id": key, "name": name, "meaning": meaning,
                      "counts": meaning != "none" and bool(row.get("counts", True)), "stops": bool(row.get("stops", False))})
    if found and all(c["meaning"] != "fine" for c in found):
        raise ValidationError("At least one condition label must mean that it is fine.")
    return found


def _attributes(value):
    found, seen = [], set()
    for row in _rows(value, "Attributes", MAX_ATTRIBUTES):
        label = _text(row.get("label"), "An attribute", 40)
        if label.casefold() in seen:
            raise ValidationError(f"“{label}” is in the list twice.")
        kind, level = row.get("kind", "text"), row.get("level", "item")
        if kind not in Attribute.Kind.values:
            raise ValidationError(f"Choose what kind of attribute “{label}” is.")
        if level not in ProductAttribute.Level.values:
            raise ValidationError(f"Choose what “{label}” belongs to.")
        seen.add(label.casefold())
        # What makes versions is always asked, unless somebody says that it may be left out.
        found.append({"label": label, "kind": kind, "level": level, "required": bool(row.get("required", level == "version")),
                      "warn_days": _days(row.get("warn_days"), "The number of days") if kind == "date" else None,
                      "choices": clean_choices(row.get("choices") or []) if kind in ("choice", "colour") else []})
    return found


def clean_setup(raw):
    """A complete and tidy setup. Raises a ValidationError with a message for each part that is wrong."""
    if not isinstance(raw, dict):
        raise ValidationError("These settings can't be read.")
    setup, errors = {}, {}

    def part(name, make):
        try:
            setup[name] = make()
        except ValidationError as exc:
            errors[name] = exc.messages

    def tracking():
        value = raw.get("tracking") or ""
        if value and value not in Product.Follow.values:
            raise ValidationError("Choose how to keep track.")
        return value

    def alert():
        given = raw.get("alert") or {}
        scope = given.get("scope") or "total"
        if scope not in Product.Scope.values:
            raise ValidationError("Choose what to count for the alert.")
        return {"on": bool(given.get("on", True)), "at": _days(given.get("at"), "The number for the alert", 1_000_000_000),
                "scope": scope}

    part("tracking", tracking)
    part("comes_back", lambda: raw.get("comes_back") if isinstance(raw.get("comes_back"), bool) else None)
    part("alert", alert)
    part("conditions", lambda: _conditions(raw.get("conditions") or []))
    part("attributes", lambda: _attributes(raw.get("attributes") or []))
    part("batches", lambda: bool(raw.get("batches", False)))
    part("expiry_days", lambda: _days(raw.get("expiry_days"), "The number of days") if raw.get("batches") else None)
    part("check_days", lambda: _days(raw.get("check_days"), "The number of days"))
    part("locks", lambda: [name for name in PARTS if name in (raw.get("locks") or [])])
    if errors:
        raise ValidationError(errors)
    if setup["tracking"] == Product.Follow.LABEL:
        setup["conditions"] = setup["conditions"] or [dict(c) for c in SIMPLE]
        if all(c["meaning"] != "none" for c in setup["conditions"]):
            raise ValidationError({"conditions": ["One label must mean that you don't have it."]})
        setup.update(batches=False, expiry_days=None, comes_back=None)
        setup["alert"].update(at=None, scope="total")
    return setup


def setup_of(product):
    """The settings that a model has now, in the same form."""
    return {
        "tracking": product.tracking, "comes_back": product.comes_back,
        "alert": {"on": product.alert_on, "at": product.low_stock_at, "scope": product.alert_scope},
        "conditions": [dict(c) for c in product.conditions],
        "attributes": [{"label": a.label, "kind": a.kind, "level": a.level, "required": a.required, "warn_days": a.warn_days,
                        "choices": [dict(c) for c in a.choices]} for a in product.own_attributes()],
        "batches": product.batches, "expiry_days": product.expiry_days, "check_days": product.check_days,
        "locks": list(product.locks)}


def asked_as(row):
    """An attribute of a setup as something that `clean_value` can check with, before there is a model."""
    return ProductAttribute(attribute=Attribute(label=row["label"], kind=row["kind"]), choices=row["choices"])


def in_words(setup):
    """For the audit log: every part as short text."""
    alert = setup["alert"]
    return {
        "how to keep track": setup["tracking"] or "as the category", "comes back": setup["comes_back"],
        "alert": "off" if not alert["on"] else f"at {alert['at']}, {alert['scope']}" if alert["at"] is not None else "on",
        "condition labels": [c["name"] + ("" if c["meaning"] == "fine" else f" ({c['meaning']})")
                             + (", stops taking" if c["stops"] else "") + ("" if c["counts"] else ", not counted")
                             for c in setup["conditions"]],
        "attributes": [f"{a['label']} ({a['kind']}, {a['level']}{', required' if a['required'] else ''}"
                       + (f", warns {a['warn_days']} days before" if a["warn_days"] is not None else "") + ")"
                       for a in setup["attributes"]],
        "batches": setup["batches"], "warn before expiry": setup["expiry_days"], "check every (days)": setup["check_days"],
        "locked": [PARTS[name] for name in setup["locks"]]}


# --- Attributes ---------------------------------------------------------------

def find_attribute(label):
    return Attribute.objects.filter(label__iexact=label.strip()).first()


def known_labels():
    """Every name to suggest: what people typed before, here or in a category."""
    labels = {}
    for label in [*Attribute.objects.values_list("label", flat=True), *CategoryField.objects.values_list("label", flat=True)]:
        labels.setdefault(label.casefold(), label)
    return sorted(labels.values(), key=str.casefold)


def _attribute(actor, row, may_create=False):
    """The attribute with this name, made if it isn't there. Its choices belong to each model."""
    found = find_attribute(row["label"])
    if found is None:
        if not may_create:
            actor.require("catalogue.manage")
        found = Attribute(label=row["label"], kind=row["kind"])
        found.full_clean()
        found.save()
        record(actor, "attribute.created", found, {"kind": [None, found.get_kind_display()]})
        return found
    if found.kind != row["kind"]:
        if row["kind"] not in FREE_KINDS or found.kind == Attribute.Kind.DATE:
            raise ValidationError({"attributes": f"“{found}” exists already, as “{found.get_kind_display()}”. "
                                                 "Use that kind, or choose another name."})
        if not may_create:
            actor.require("catalogue.manage")
        _change_kind(actor, found, row["kind"])
    return found


def _change_kind(actor, attribute, kind):
    """Everything that was filled in stays, so this is only for a kind that takes any value."""
    before, attribute.kind = attribute.get_kind_display(), kind
    attribute.save(update_fields=["kind"])
    record(actor, "attribute.updated", attribute, {"kind": [before, attribute.get_kind_display()]})


def make_room(actor, label, value):
    """“12m” doesn't fit an attribute that takes numbers, so from now on it takes any text. Dates stay dates."""
    found = find_attribute(label)
    if found and found.kind in (Attribute.Kind.NUMBER, Attribute.Kind.YESNO):
        try:
            clean_value(found, value)
        except ValidationError:
            if len(value) <= 200:
                _change_kind(actor, found, Attribute.Kind.TEXT)


def _add_choices(own, choices):
    """Offer these from now on, for this model only."""
    together = clean_choices([*own.choices, *choices])
    if together != own.choices:
        own.choices = together
        own.save(update_fields=["choices"])


def clean_value(field, raw):
    """One value of a CategoryField, Attribute or ProductAttribute, as it is stored. Empty stays empty."""
    value = str(raw).strip() if raw is not None else ""
    if not value:
        return ""
    if len(value) > 200:
        raise ValidationError(f"{field.label} can have up to 200 characters.")
    if field.kind == "number" and not re.fullmatch(r"-?[0-9]{1,15}([.][0-9]{1,6})?", value):
        raise ValidationError(f"{field.label} must be a number.")
    if field.kind == "date":
        try:
            return date.fromisoformat(value).isoformat()
        except ValueError as exc:
            raise ValidationError(f"{field.label} must be a date such as 2027-03-31.") from exc
    if field.kind == "yesno":
        if value.lower() not in ("yes", "no"):
            raise ValidationError(f"{field.label} must be yes or no.")
        return value.lower()
    if field.kind in ("choice", "colour"):  # written as in the list, whatever the capitals
        return next((c["name"] for c in field.choices if c["name"].casefold() == value.casefold()), value)
    return value


# --- Changing the settings of a model --------------------------------------------

@transaction.atomic
def create_product(actor, *, template=None, setup=None, place=None, values=None, image=None, **details):
    """A new model with settings of its own. `template` fills in what `details` and `setup` leave out.

    `values` are the attributes that are the same for all, by their name: {"Material": "PLA"}.
    """
    actor.require("items.add")
    if template is not None:
        for name, value in template.details.items():
            if details.get(name) is None and name in DETAILS:  # an empty text was made empty on purpose
                details[name] = value
        if image is None and template.image:
            with template.image.open("rb") as stream:
                image = ContentFile(stream.read(), name="picture")
    chosen = clean_setup(setup if setup is not None else template.setup if template else {})
    if template is not None:
        _use_known_kinds(chosen)
    if details.get("low_stock_at") is not None and chosen["alert"]["at"] is None:
        chosen["alert"]["at"] = details["low_stock_at"]
    details.pop("low_stock_at", None)
    if template is not None:
        locked = clean_setup(template.setup)
        _use_known_kinds(locked)
        chosen["locks"] = locked["locks"]
        for part in _changed_parts(locked, chosen):
            if part in locked["locks"] and not actor.can("templates.manage"):
                raise ValidationError({part: f"“{PARTS[part]}” is locked by the template “{template}”."})
    product = services._create_product(actor, image, details)
    product.template = template
    # Making a model from a template may use every attribute that is in it.
    _write_setup(actor, product, chosen, place, values or {}, may_create=template is not None and setup is None, new=True)
    product.save()
    if chosen != clean_setup({}):
        words = {k: v for k, v in in_words(chosen).items() if v not in (None, [], False)}
        record(actor, "product.setup", product, diff({}, words), note=f"From the template {template}" if template else "")
    return product


def _use_known_kinds(setup):
    """An attribute can have become another kind since a template was made."""
    known = {a.label.casefold(): a.kind for a in Attribute.objects.all()}
    for row in setup["attributes"]:
        row["kind"] = known.get(row["label"].casefold(), row["kind"])


def _changed_parts(before, after):
    """Names of PARTS that differ. When a batch warns belongs to “batches”."""
    changed = {("batches" if name == "expiry_days" else name) for name in before
               if name != "locks" and before[name] != after[name]}
    if "attributes" in changed and _without_choices(before) == _without_choices(after):
        changed.remove("attributes")  # a list gets longer by using it
    return changed


def _without_choices(setup):
    return [{k: v for k, v in row.items() if k != "choices"} for row in setup["attributes"]]


@transaction.atomic
def change_setup(actor, product, setup, *, place=None, values=None, expected_version=None):
    """Replace the settings of a model. `values` may leave attributes out; those keep what they have."""
    actor.require("items.edit")
    product = services._lock_product(product)
    if expected_version is not None and product.version != expected_version:
        raise ValidationError("Someone else changed this item while you were editing it. "
                              "Open it again to see their changes, then redo yours.", code="conflict")
    services._check_model_owner(actor, product)
    before = setup_of(product)
    old_values, old_place = _values(product), product.alert_place
    old_choices = _choice_names(before)
    setup = clean_setup({**setup, "locks": setup.get("locks", before["locks"])})
    if not actor.can("templates.manage"):
        setup["locks"] = before["locks"]
        for part in _changed_parts(clean_setup(before), setup):
            if part in before["locks"]:
                raise ValidationError({part: f"“{PARTS[part]}” is locked by the template"
                                             f"{f' “{product.template}”' if product.template else ''}."})
    _write_setup(actor, product, setup, place, values or {})
    changes = {**diff(in_words(before), in_words(setup_of(product))), **diff(old_values, _values(product))}
    new_choices = _choice_names(setup)
    changes |= {f"choices of {label}": [names, new_choices[label]] for label, names in old_choices.items()
                if names != new_choices.get(label, names)}
    if old_place != product.alert_place:
        changes["alert for the place"] = [str(old_place or "") or None, str(product.alert_place or "") or None]
    if changes:
        services._touch(actor, product)
        record(actor, "product.setup", product, changes)
    return product


def _values(product):
    return {a.label: a.value for a in product.own_attributes(ProductAttribute.Level.ITEM) if a.value}


def _choice_names(setup):
    return {row["label"]: [c["name"] for c in row["choices"]] for row in setup["attributes"]
            if row["kind"] in ("choice", "colour")}


def _write_setup(actor, product, setup, place, values, may_create=False, new=False):
    old_follow, old_conditions = product.follow, product.conditions
    if setup["alert"]["scope"] == Product.Scope.PLACE and place is None and setup["alert"]["at"] is not None and not new:
        raise ValidationError({"alert": "Choose the place that the alert is about."})
    product.tracking, product.comes_back = setup["tracking"], setup["comes_back"]
    product.alert_on, product.low_stock_at = setup["alert"]["on"], setup["alert"]["at"]
    product.alert_scope = setup["alert"]["scope"]
    product.alert_place = place if product.alert_scope == Product.Scope.PLACE else None
    product.conditions, product.locks = setup["conditions"], setup["locks"]
    product.batches, product.expiry_days, product.check_days = setup["batches"], setup["expiry_days"], setup["check_days"]
    _write_attributes(actor, product, setup["attributes"], values, may_create, new)
    if not new:
        _follow_along(product, old_follow, old_conditions)
    product.save()


def _write_attributes(actor, product, rows, values, may_create, new):
    given = {label.strip().casefold(): value for label, value in values.items()}
    existing = {a.label.casefold(): a for a in product.attributes.select_related("attribute")}
    errors, spread = {}, {}
    for order, row in enumerate(rows):
        own = existing.pop(row["label"].casefold(), None)
        attribute = _attribute(actor, row, may_create)
        if own is None:
            own = ProductAttribute(product=product, attribute=attribute)
        elif own.level != row["level"]:
            _change_level(product, own, row["level"])
            if row["level"] == ProductAttribute.Level.VERSION and own.value and not own.is_off:
                spread[own.key] = own.value  # it was the same for all, so that is what the ones that are here have
        own.level, own.required, own.warn_days = row["level"], row["required"], row["warn_days"]
        if row["choices"] or not own.is_off:  # one that was switched off comes back with its old list
            own.choices = row["choices"]
        own.order, own.is_off = order, False
        if own.level == ProductAttribute.Level.ITEM:
            before = own.value
            if row["label"].casefold() in given:
                try:
                    own.value = clean_value(own, given[row["label"].casefold()])
                except ValidationError as exc:
                    errors[f"value:{attribute.label}"] = exc.messages
            if own.required and not own.value and (new or before):  # what was empty before may stay empty
                errors.setdefault(f"value:{attribute.label}", [f"{attribute} is required."])
            if own.value and attribute.kind in ("choice", "colour"):
                own.choices = clean_choices([*own.choices, own.value])
        else:
            own.value = ""
        own.save()
    for own in existing.values():
        if own.level == ProductAttribute.Level.VERSION and not own.is_off and _is_used(product, own):
            raise ValidationError({"attributes": f"“{own.label}” is filled in already, so it can't be removed. "
                                                 "Empty it everywhere first."})
        own.is_off = True
        own.save(update_fields=["is_off"])
    if errors:
        raise ValidationError(errors)
    if hasattr(product, "_prefetched_objects_cache"):
        product._prefetched_objects_cache.pop("attributes", None)
    product.attribute_text = " ".join(a.shown for a in product.own_attributes(ProductAttribute.Level.ITEM) if a.value)
    for key, value in spread.items():
        _fill_in(product, key, value)


def _is_used(product, own):
    """Whether one of its versions says something about this attribute."""
    return any(variant.values.get(own.key) for variant in product.variants.all())


def _change_level(product, own, level):
    if own.level == ProductAttribute.Level.VERSION and _is_used(product, own):
        raise ValidationError({"attributes": f"“{own.label}” isn't the same for all of them, so this can't change. "
                                             "Empty it everywhere first."})
    if own.level == ProductAttribute.Level.PIECE and Item.objects.filter(product=product, extra__has_key=own.key).exists():
        raise ValidationError({"attributes": f"“{own.label}” is filled in for single pieces already, so it stays with those."})


def _follow_along(product, old_follow, old_conditions):
    """Make what is there fit a new way to keep track, and new condition labels."""
    items = Item.objects.select_for_update(of=("self",)).filter(product=product)
    if product.follow != old_follow:
        if product.by_label:
            if items.exclude(number=None).exists():
                raise ValidationError({"tracking": "This has numbered pieces, so a label alone isn't enough for it."})
            if services.Loan.objects.open().filter(item__product=product).exists():
                raise ValidationError({"tracking": "Somebody still has some of these. Record the return first."})
            Stock.objects.filter(item__product=product, quantity__gt=1).update(quantity=1)
        elif product.by_piece and product.serial_rule == "required":
            raise ValidationError({"tracking": "The category requires serial numbers. Make them optional first."})
    if product.conditions != old_conditions or product.follow != old_follow:
        known = [c["id"] for c in product.conditions]
        items.exclude(condition__in=known).update(condition=product.first_condition())
        if product.by_label:
            for item in items:
                item.product = product
                services._settle_label(item)


# --- Versions -----------------------------------------------------------------

def in_sentence(label):
    """“Length” is “length” inside a sentence, but “CAS number” stays as it is."""
    return label if label[1:2].isupper() else label[:1].lower() + label[1:]


def _version_values(product, given, before=None):
    """{Attribute.key: value} for each attribute that makes versions, without the empty ones. `given` has the same keys.

    One that is always asked must be filled in. `before` has the old values: what was empty there may stay empty.
    """
    values, errors = {}, {}
    splitting = product.own_attributes(ProductAttribute.Level.VERSION)
    if not splitting:
        raise ValidationError("Add a detail first that says what is different, such as Length.")
    for own in splitting:
        try:
            value = clean_value(own, given.get(own.key))
        except ValidationError as exc:
            errors[own.key] = exc.messages
            continue
        if value:
            values[own.key] = value
        elif own.required and (before is None or before.get(own.key)):
            errors[own.key] = [f"Say the {in_sentence(own.label)}."]
    if errors:
        raise ValidationError(errors)
    for own in splitting:
        if own.key in values and own.kind in ("choice", "colour"):
            _add_choices(own, [values[own.key]])
    return values


def _same_version(product, values, but=None):
    """The version that has exactly these values, whatever the capitals."""
    keys = [own.key for own in product.own_attributes(ProductAttribute.Level.VERSION)]

    def plain(row):
        return {key: row[key].casefold() for key in keys if row.get(key)}

    return next((v for v in product.variants.all() if v != but and plain(v.values) == plain(values)), None)


def _version_name(product, values, but=None):
    """“1m, Black”. When another version would be called the same, it says what each value is."""
    filled = [own for own in product.own_attributes(ProductAttribute.Level.VERSION) if values.get(own.key)]
    most = Variant._meta.get_field("name").max_length
    taken = {v.name.casefold() for v in product.variants.all() if v != but}
    short = ", ".join(own.show(values[own.key]) for own in filled)
    full = ", ".join(f"{own.label}: {own.show(values[own.key])}" for own in filled)
    n = 2
    for name in (short, full):
        if len(name) <= most and name.casefold() not in taken:
            return name
    while (name := f"{short[:most - 6]}… {n}").casefold() in taken:
        n += 1
    return name


def _new_version(product, values):
    if product.variants.count() >= MAX_VERSIONS:
        raise ValidationError(f"One item can have up to {MAX_VERSIONS} different kinds.")
    variant = Variant(product=product, name=_version_name(product, values), values=values)
    variant.full_clean()
    variant.save()
    return variant


@transaction.atomic
def version_for(actor, product, given, before=None):
    """The version with these values. It is made when it doesn't exist. Without any value there is none."""
    actor.require("items.add", "items.edit")
    product = services._lock_product(product)
    values = _version_values(product, given, before)
    if not values:
        return None
    found = _same_version(product, values)
    if found:
        if found.is_archived:
            found.is_archived = False
            found.save(update_fields=["is_archived"])
        return found
    variant = _new_version(product, values)
    record(actor, "version.created", product, {"version": [None, variant.name]})
    return variant


def _fill_in(product, key, value):
    """Say this about everything that is there already and doesn't say it yet."""
    for variant in list(product.variants.all()):
        if variant.values.get(key):
            continue
        values = {**variant.values, key: value}
        same = _same_version(product, values, but=variant)
        if same:
            variant.items.update(variant=same)
            variant.delete()
            variant = same
        else:
            variant.values, variant.name = values, _version_name(product, values, but=variant)
            variant.save()
        _find_by_version(variant)
    unknown = product.items.filter(variant=None)
    if unknown.exists():
        variant = _same_version(product, {key: value}) or _new_version(product, {key: value})
        unknown.update(variant=variant)
        _find_by_version(variant)


# --- Details that somebody adds along the way ---------------------------------------

def start_from(template):
    """The setup of something new, with or without a template."""
    setup = clean_setup(template.setup if template else {})
    _use_known_kinds(setup)
    return setup


def with_details(setup, rows):
    """A copy of a setup that also asks for `rows`: [{"label", "always"}]. Each combination gets its own count."""
    setup = {**setup, "alert": dict(setup["alert"]), "attributes": [dict(row) for row in setup["attributes"]]}
    here = {row["label"].casefold(): row for row in setup["attributes"]}
    split = any(row["level"] == "version" for row in setup["attributes"])
    for row in rows:
        own = here.get(row["label"].casefold())
        if own is None:
            known = find_attribute(row["label"])
            own = here[row["label"].casefold()] = {
                "label": known.label if known else row["label"], "kind": known.kind if known else "text", "level": "version",
                "required": False, "warn_days": None, "choices": []}
            setup["attributes"].append(own)
        elif own["level"] == "item":
            own.update(level="version", required=False)
        own["required"] = own["required"] or row["always"]
    if not split and setup["alert"]["scope"] == "total" and "alert" not in setup["locks"] \
            and setup["tracking"] != Product.Follow.LABEL and any(r["level"] == "version" for r in setup["attributes"]):
        setup["alert"]["scope"] = "version"
    return setup


@transaction.atomic
def add_details(actor, product, rows):
    """Let an item say more, with `rows` as in `with_details`. `old` is what the ones that are here already have."""
    actor.require("items.edit")
    for row in rows:
        for value in filter(None, (row.get("value"), row.get("old"))):
            make_room(actor, row["label"], value)
    product = change_setup(actor, product, with_details(setup_of(product), rows), place=product.alert_place)
    own = {a.label.casefold(): a for a in product.own_attributes(ProductAttribute.Level.VERSION)}
    for row in rows:
        attribute = own.get(row["label"].casefold())
        if row.get("old") and attribute:
            old = clean_value(attribute, row["old"])
            if attribute.kind in ("choice", "colour"):
                _add_choices(attribute, [old])
            _fill_in(product, attribute.key, old)
    return product


# The labels to offer for something that has none yet. The first is for what nobody said anything about.
UNMARKED = "Not marked"
USUAL = ["New", "Used", "To be repaired"]


def with_condition(setup, name):
    """(a copy of the setup that has this condition label, the id of the label)."""
    conditions = [dict(c) for c in setup["conditions"]] or [{"name": UNMARKED}]
    if not any(c["name"].casefold() == name.casefold() for c in conditions):
        broken = name.casefold() == USUAL[-1].casefold()
        conditions.append({"name": name, "counts": not broken, "stops": broken})
    setup = {**setup, "conditions": _conditions(conditions)}
    return setup, next(c["id"] for c in setup["conditions"] if c["name"].casefold() == name.casefold())


@transaction.atomic
def update_version(actor, variant, given=None, *, low_stock_at=None, alert_on=None):
    """Change its values, and its own alert. Empty means that it follows the model."""
    actor.require("items.edit")
    product = services._lock_product(variant.product)
    services._check_model_owner(actor, product)
    if "alert" in product.locks and (low_stock_at, alert_on) != (variant.low_stock_at, variant.alert_on) \
            and not actor.can("templates.manage"):
        raise ValidationError({"low_stock_at": "Only who manages templates can change this warning."})
    variant = Variant.objects.select_for_update().get(pk=variant.pk)
    before = {"version": variant.name, "warns at": variant.low_stock_at, "alert": variant.alert_on}
    if given is not None:
        values = _version_values(product, given, variant.values)
        if not values:
            raise ValidationError("Fill in at least one.")
        if _same_version(product, values, but=variant):
            raise ValidationError("There is one with these details already.")
        variant.values, variant.name = values, _version_name(product, values, but=variant)
    variant.low_stock_at, variant.alert_on = low_stock_at, alert_on
    variant.full_clean()
    variant.save()
    if variant.name != before["version"]:
        _find_by_version(variant)
    changes = diff(before, {"version": variant.name, "warns at": variant.low_stock_at, "alert": variant.alert_on})
    if changes:
        record(actor, "version.updated", product, changes, note=variant.name)
    return variant


def _find_by_version(variant):
    """The name of a version is in the text that the search looks in."""
    for item in variant.items.with_product():
        Item.objects.filter(pk=item.pk).update(extra_text=services._extra_text(item))


@transaction.atomic
def delete_version(actor, variant):
    """Only one that nothing belongs to. Otherwise archiving its items is the way."""
    actor.require("items.delete")
    product = services._lock_product(variant.product)
    if variant.items.exists():
        raise ValidationError(f"There are still records of “{product}, {variant}”. Delete those first.")
    record(actor, "version.deleted", product, {"version": [variant.name, None]})
    variant.delete()


@transaction.atomic
def combine(actor, product, others, label, names, kind="choice"):
    """Turn similar models into versions of one. `names` is {model id: value}, for `product` as well.

    Records keep their id, so printed labels keep working.
    """
    for capability in ("items.edit", "items.delete"):
        actor.require(capability)
    product = services._lock_product(product)
    others = [services._lock_product(other) for other in sorted(others, key=lambda p: p.pk) if other.pk != product.pk]
    everything = [product, *others]
    if not others:
        raise ValidationError("Choose at least two items.")
    for one in everything:
        services._check_model_owner(actor, one)
        if (one.category_id, one.follow, one.unit) != (product.category_id, product.follow, product.unit):
            raise ValidationError(f"“{one}” is in another category, has another unit or is kept track of in another way.")
        if one.variants.exists():
            raise ValidationError(f"“{one}” is counted by details already, such as a color.")
    typed = [str(names.get(one.pk, "")).strip().casefold() for one in everything]
    if "" in typed or len(set(typed)) != len(typed):
        raise ValidationError("Give each of them a different value.")
    setup = setup_of(product)
    setup["attributes"] = [a for a in setup["attributes"] if a["label"].casefold() != label.strip().casefold()]
    setup["attributes"].insert(0, {"label": label, "kind": kind, "level": "version", "required": True})
    if product.low_stock_at is not None and setup["alert"]["scope"] == "total":
        setup["alert"]["scope"] = "version"
    change_setup(actor, product, setup, place=product.alert_place)
    product = Product.objects.get(pk=product.pk)
    key = product.own_attributes(ProductAttribute.Level.VERSION)[0].key
    for one in everything:
        variant = version_for(actor, product, {key: names[one.pk]})
        if one.pk != product.pk:
            if one.low_stock_at != product.low_stock_at:
                Variant.objects.filter(pk=variant.pk).update(low_stock_at=one.low_stock_at)
            for item in list(one.items.all()):
                item = services._lock(item)
                services._move_to(item, product, None)  # its condition and details as well
                item.variant = variant
                item.extra_text = services._extra_text(item)
                item.save()
                record(actor, "upgrade.combined", item, {"model": [str(one), str(product)]})
            services._delete_product(actor, one)
        else:
            product.items.filter(variant=None).update(variant=variant)
            _find_by_version(variant)
    return Product.objects.get(pk=product.pk)


# --- Templates ----------------------------------------------------------------

FOLLOWED = {"": "Followed as its category", "label": "Only a label", "counted": "A count", "pieces": "Each piece"}


def about(template):
    """One line on what a template does."""
    setup = clean_setup(template.setup)
    parts = [", ".join(filter(None, [template.details.get("manufacturer"), template.details.get("model_number")])),
             FOLLOWED[setup["tracking"]]]
    for what, names in (("asks for", [a["label"] for a in setup["attributes"]]),
                        ("labels", [c["name"] for c in setup["conditions"]]),
                        ("locked", [PARTS[part].lower() for part in setup["locks"]])):
        if names:
            parts.append(f"{what}: {', '.join(names)}")
    return "; ".join(filter(None, parts)) + "."


def _clean_template(template):
    template.name = template.name.strip()
    details = template.details if isinstance(template.details, dict) else {}
    kept = {}
    for name in DETAILS:
        most = Product._meta.get_field(name).max_length
        if value := _text(details.get(name), Product._meta.get_field(name).verbose_name.capitalize(), most, needed=False):
            kept[name] = value
    template.details, template.setup = kept, clean_setup(template.setup)
    template.full_clean()


def _template_words(template):
    return {"name": template.name, "category": str(template.category or "") or None, **template.details,
            **in_words(clean_setup(template.setup))}


@transaction.atomic
def save_template(actor, template=None, *, image=None, remove_image=False, expected_version=None, **values):
    """Create or change a template. What was made with it stays as it is."""
    actor.require("templates.manage")
    return _save_template(actor, template, image, remove_image, expected_version, values)


def _save_template(actor, template, image, remove_image, expected_version, values):
    created = template is None
    template = Template(created_by=actor.user) if created else Template.objects.select_for_update().get(pk=template.pk)
    if not created and expected_version is not None and template.version != expected_version:
        raise ValidationError("Someone else changed this template while you were editing it. "
                              "Open it again to see their changes, then redo yours.", code="conflict")
    before, old_setup = {} if created else _template_words(template), None if created else clean_setup(template.setup)
    for name, value in values.items():
        if name not in ("name", "category", "details", "setup"):
            raise ValueError(name)
        setattr(template, name, value)
    _clean_template(template)
    twins = Template.objects.active().filter(name__iexact=template.name, category=template.category).exclude(pk=template.pk)
    if twins.exists() and (created or before["name"] != template.name or before["category"] != (
            str(template.category or "") or None)):
        raise ValidationError({"name": "There is already a template with this name in this category."})
    changes = diff(before, _template_words(template))
    if not created and not changes and template.setup != old_setup:  # such as a choice, which the words leave out
        changes["other settings"] = [None, "changed"]
    if image or (remove_image and template.image):
        changes["picture"] = ["yes" if template.image else "no", "yes" if image else "no"]
        if template.image:
            services.delete_files_after_commit([(template.image.storage, template.image.name)])
        template.image = ""
        if image:
            template.image.save("picture", services._product_picture(image), save=False)
    if created or changes:
        template.updated_by = actor.user
        template.version += 0 if created else 1
        template.save()
        # So that using it later needs no more permission than adding something.
        for row in template.setup["attributes"]:
            _attribute(actor, row, may_create=True)
        record(actor, "template.created" if created else "template.updated", template,
               {k: v for k, v in changes.items() if v[1] not in (None, "", [])} if created else changes)
    return template


@transaction.atomic
def clone_template(actor, template, name="", *, image=None, remove_image=False, **changes):
    """A copy, with `changes` to its category, details or setup. The original stays as it is."""
    actor.require("templates.manage")
    values = {"category": template.category, "details": template.details, "setup": template.setup, **changes}
    name, n = name.strip() or f"{template.name[:145]} (copy)", 2
    start = name[:150]
    while Template.objects.active().filter(name__iexact=name, category=values["category"]).exists():
        name, n = f"{start} {n}", n + 1
    copy = _save_template(actor, None, image, False, None, {**values, "name": name})
    if template.image and not image and not remove_image:
        with template.image.open("rb") as stream:
            copy.image.save("picture", ContentFile(stream.read()))
    return copy


@transaction.atomic
def set_template_archived(actor, template, archived):
    actor.require("templates.manage")
    template = Template.objects.select_for_update().get(pk=template.pk)
    if template.is_archived != archived:
        template.is_archived = archived
        template.save(update_fields=["is_archived"])
        record(actor, "template.archived" if archived else "template.restored", template)
    return template


@transaction.atomic
def delete_template(actor, template):
    """What was made with it stays, and keeps its settings and locks."""
    actor.require("templates.manage")
    record(actor, "template.deleted", template, {k: [v, None] for k, v in _template_words(template).items()
                                                 if v not in (None, [], False)})
    if template.image:
        services.delete_files_after_commit([(template.image.storage, template.image.name)])
    template.delete()


def same_template(category, setup):
    """A template that would fill in the same settings, for this category or for all."""
    setup = clean_setup(setup)
    for template in Template.objects.active().filter(Q(category=category) | Q(category=None)):
        other = clean_setup(template.setup)
        if not _changed_parts(other, setup):
            return template
    return None


@transaction.atomic
def template_from(actor, product):
    """Save the settings of a model as a template, unless there is one like it. Everybody who adds things may do this.

    Returns the template, or nothing when there was no need: the same one exists, or everything is as usual.
    """
    actor.require("items.add")
    setup = clean_setup({**setup_of(product), "locks": []})
    usual = clean_setup({"alert": {"at": setup["alert"]["at"]}})  # a number to warn at is nothing special
    if not _changed_parts(usual, setup) or same_template(product.category, setup):
        return None
    name, n = product.name, 2
    while Template.objects.active().filter(name__iexact=name, category=product.category).exists():
        name, n = f"{product.name[:150]} {n}", n + 1
    return _save_template(actor, None, None, False, None, {"name": name, "category": product.category, "setup": setup})
