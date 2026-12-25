"""CSV import and export."""
import csv
import io
import re
from collections import namedtuple

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import prefetch_related_objects

from accounts.models import User
from audit.log import record

from . import services, setups
from .models import Attribute, Category, Group, Item, Location, Product, ProductAttribute, Stock, Template

Level = ProductAttribute.Level
COLUMNS = ["name", "category", "groups", "description", "quantity", "unit", "room", "cabinet", "spot", "manufacturer",
           "model_number", "part_number", "piece", "serial_number", "low_stock_at", "notes", "piece_description", "extra",
           "owner", "tracking", "attributes", "version", "condition", "batch", "expires"]
OLDER = ["group", "type"]  # in files from version 1.3 and before
REQUIRED = {"name", "category", "quantity", "room"}
EXAMPLES = [  # in the template that people can download
    {"name": "Cisco Catalyst 9200", "category": "Switches", "groups": "Head office | Spares", "quantity": 1,
     "description": "24-port access switch", "unit": "pcs", "room": "IT Storage Room", "spot": "Shelf A2",
     "manufacturer": "Cisco", "model_number": "C9200-24T", "piece": 1, "serial_number": "FOC2345X0AB"},
    {"name": "Cisco Catalyst 9200", "category": "Switches", "quantity": 1, "unit": "pcs", "room": "Server Room",
     "cabinet": "Rack 1", "spot": "Shelf 3", "manufacturer": "Cisco", "model_number": "C9200-24T", "piece": 2},
    {"name": "A4 paper", "category": "Stationery", "quantity": 20, "unit": "reams", "room": "Front Office",
     "spot": "Cupboard", "manufacturer": "Double A", "low_stock_at": 5},
    {"name": "Work gloves", "category": "Workwear", "quantity": 4, "unit": "pairs", "room": "Workshop",
     "attributes": "Material: Leather", "version": "Size: M"},
    {"name": "Work gloves", "category": "Workwear", "quantity": 6, "unit": "pairs", "room": "Workshop",
     "attributes": "Material: Leather", "version": "Size: L"},
    {"name": "Hand soap", "category": "Cleaning", "quantity": 1, "room": "Front Office", "tracking": "label",
     "condition": "Running low"},
]
MAX_ROWS = 20_000
_FORMULA = ("=", "+", "-", "@", "\t", "\r")


class ImportFailed(ValidationError):
    """Carries every problem found, each with its row number."""


def _guard(value):
    """Stop spreadsheet programs from running a cell as a formula. A quote that was there already gets one as well."""
    text = "" if value is None else str(value)
    return f"'{text}" if text.lstrip("'").startswith(_FORMULA) else text


def _unguard(value):
    text = (value or "").strip()
    return text[1:] if text.startswith("'") and text.lstrip("'").startswith(_FORMULA) else text


def _join(parts):
    """Several things in one cell: “Color: Green | Size: M”. A line in a value itself gets a backslash."""
    return " | ".join(part.replace("|", "\\|") for part in parts)


def _split(text):
    parts = re.split(r"(?<!\\)\|", text)
    return [part for part in (p.replace("\\|", "|").strip() for p in parts) if part]


def _labelled(part, labels):
    """(“Color”, “Green”) from “Color: Green”, or ("", the whole text). A name we know may have a colon in it."""
    for label in sorted(labels, key=len, reverse=True):
        if part.casefold().startswith(f"{label}:".casefold()):
            return label, part[len(label) + 1:].strip()
    label, colon, value = part.partition(":")
    return (label.strip(), value.strip()) if colon and label.strip() else ("", part)


def export_csv(actor, stream, items=None, empty=None):
    """One row per piece or counted amount and location, in the same layout the import reads.

    `empty` are the models that have nothing yet. They get a row with quantity 0.
    """
    actor.require("inventory.export")
    if items is None:
        items, empty = Item.objects.active(), Product.objects.filter(items=None)
    writer = csv.writer(stream)
    writer.writerow(COLUMNS)
    count = 0

    def write(product, item=None, stock=None):
        writer.writerow([_guard(v) for v in (
            product.name, product.category.name, _join(g.name for g in item.groups.all()) if item else "",
            product.description, stock.quantity if stock else 0, product.unit,
            stock.location.room if stock else "", stock.location.cabinet if stock else "",
            stock.location.spot if stock else "",
            product.manufacturer, product.model_number, product.part_number, item.number if item else None,
            item.serial_number if item else "", product.low_stock_at, item.notes if item else "",
            item.description if item else "",
            _join(f"{field.label}: {value}" for field, value in item.extra_details()) if item else "",
            (item.owner.username if item.owner_id else item.owner_name) if item else "",
            product.tracking, _join(f"{own.label}: {own.value}" for own in product.own_attributes(Level.ITEM) if own.value),
            describe_version(product, item.variant) if item and item.variant_id else "",
            (item.condition_label or {}).get("name", "") if item else "", item.batch if item else "",
            item.expires if item else None)])

    query = items.with_product().prefetch_related("stock__location", "groups", "product__category__fields",
                                                  "product__attributes__attribute")
    for item in query.iterator(chunk_size=500):
        count += 1
        for stock in list(item.stock.all()) or [None]:
            write(item.product, item, stock)
    for product in empty.select_related("category").prefetch_related("attributes__attribute") \
            if empty is not None else []:
        count += 1
        write(product)
    record(actor, "inventory.exported", note=f"{count} items")
    return count


def describe_version(product, variant):
    """“Color: Green | Size: M”"""
    return _join(f"{own.label}: {variant.values[own.key]}" for own in product.own_attributes(Level.VERSION)
                 if variant.values.get(own.key))


def read_text(data):
    if b"\0" in data and not data.startswith((b"PK", b"\xd0\xcf")):
        raise ImportFailed("This file isn't plain text. In Excel, choose Save As and pick “CSV UTF-8”.")
    if data.startswith((b"PK", b"\xd0\xcf")):
        raise ImportFailed("This is an Excel workbook. In Excel, choose Save As and pick “CSV UTF-8”.")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ImportFailed("This file isn't UTF-8. In Excel, choose Save As and pick “CSV UTF-8”.") from exc


def import_csv(actor, text, *, dry_run=False, create_missing=False):
    """Import everything or nothing.

    Rows with the same name, brand, model and part number belong to one model. A row with
    a piece number or a serial number is one piece; any other is a counted amount, which can
    be in several locations. What already exists gets its quantity at that location replaced
    and its non-empty columns updated. Files from version 1.3 work too.

    An amount is known by its version, condition, batch and date as well, just as in the inventory.
    How a model is kept track of is only read for a new one: a file never changes the settings of
    a model, except that “create missing” adds the attributes, versions and labels it names.
    """
    actor.require("inventory.import")
    rows = _parse(text)
    summary = {"rows": len(rows), "created": 0, "updated": 0, "unchanged": 0}
    errors = []
    with transaction.atomic():
        lookup = _Lookup(actor, create_missing)
        for number, row in rows:
            try:
                with transaction.atomic():
                    summary[_import_row(actor, row, lookup)] += 1
            except ValidationError as exc:
                lookup.forget_new()
                errors += [f"Row {number}: {message}" for message in _messages(exc)]
                if len(errors) >= 50:
                    errors.append("Stopped after 50 problems.")
                    break
            else:
                lookup.keep_new()
        if errors:
            raise ImportFailed(errors)
        if dry_run:
            transaction.set_rollback(True)
        else:
            record(actor, "inventory.imported",
                   note=f"{summary['rows']} rows: {summary['created']} added, {summary['updated']} updated")
    return summary


def _messages(exc):
    if hasattr(exc, "error_dict"):
        return [f"{field.replace('_', ' ')}: {m}" if field != "__all__" else m
                for field, messages in exc.message_dict.items() for m in messages]
    return exc.messages


def _parse(text):
    sample = text[:4096].splitlines()[0] if text.strip() else ""
    delimiter = max(",;\t", key=sample.count) if sample else ","
    reader = csv.DictReader(io.StringIO(text, newline=""), delimiter=delimiter)
    headers = [(h or "").strip().lower().replace(" ", "_") for h in reader.fieldnames or []]
    missing = REQUIRED - set(headers)
    if missing:
        raise ImportFailed(f"Missing columns: {', '.join(sorted(missing))}. "
                           "Download the template to see the expected layout.")
    unknown = [h for h in headers if h and h not in COLUMNS + OLDER]
    if unknown:
        raise ImportFailed(f"Unknown columns: {', '.join(unknown)}.")
    reader.fieldnames = headers
    rows = []
    try:
        for row in reader:
            if None in row:
                raise ImportFailed(f"Row {reader.line_num}: has more cells than there are columns.")
            values = {key: _unguard(value) for key, value in row.items() if key}
            if any(values.values()):
                rows.append((reader.line_num, values))
            if len(rows) > MAX_ROWS:
                raise ImportFailed(f"A file can have up to {MAX_ROWS} rows. Split it into smaller files.")
    except csv.Error as exc:
        raise ImportFailed(f"Row {reader.line_num}: {exc}") from exc
    if not rows:
        raise ImportFailed("The file has no rows to import.")
    return rows


class _Lookup:
    """Finds, and if allowed creates, categories, groups and locations by name."""

    def __init__(self, actor, create_missing):
        self.actor, self.create_missing = actor, create_missing
        self.known, self.new = {}, []
        self.models = set()  # the models that this file already said something about
        self.made = set()  # and the ones that it made
        self.used = set()  # (item, location) pairs that already had their row
        for category in Category.objects.all():
            self.known["category", category.name.lower()] = category
        for group in Group.objects.all():
            self.known["group", group.name.lower()] = group
        for location in Location.objects.all():
            self.known["location", *(part.lower() for part in (location.room, location.cabinet, location.spot))] = location

    def forget_new(self):
        # The row was rolled back, so anything it created is gone.
        for key in self.new:
            self.known.pop(key, None)
        self.new = []

    def keep_new(self):
        self.new = []

    def _get(self, key, label, create):
        if key not in self.known:
            if not self.create_missing:
                raise ValidationError(f"{label} doesn't exist yet. Create it first, or import with "
                                      "“create missing” turned on.")
            self.known[key] = create()
            self.new.append(key)
        return self.known[key]

    def category(self, name):
        if not name:
            raise ValidationError("category: This field is required.")
        return self._get(("category", name.lower()), f"Category “{name}”",
                         lambda: services.save_entry(self.actor, Category, name=name))

    def groups(self, row, category):
        """The groups in this row, or None when the file doesn't say."""
        if "groups" in row:
            names = _split(row["groups"])
        elif "group" in row:  # 1.3 had one for every item, and “General” meant none
            names = [row["group"]] if row["group"] and row["group"].lower() != "general" else []
            # The update to 1.4 put the category in front where two groups had the same name.
            names = [f"{category.name} – {n}" if ("group", f"{category.name} – {n}".lower()) in self.known else n
                     for n in names]
        else:
            return None
        return [self._get(("group", name.lower()), f"Group “{name}”",
                          lambda name=name: services.save_entry(self.actor, Group, name=name)) for name in names]

    def location(self, *path):
        room, cabinet, spot = Location.tidy(*path)
        if not room:
            raise ValidationError("room: This field is required.")
        label = ", ".join(filter(None, [room, cabinet, spot]))
        return self._get(("location", room.lower(), cabinet.lower(), spot.lower()), f"Location “{label}”",
                         lambda: services.save_entry(self.actor, Location, room=room, cabinet=cabinet, spot=spot))


def _whole_number(row, column, blank=None):
    value = row.get(column, "")
    if value == "":
        if blank is None and column == "quantity":
            raise ValidationError("quantity: This field is required.")
        return blank
    if not value.isascii() or not value.isdigit():
        raise ValidationError(f"{column}: “{value}” is not a whole number.")
    return int(value)


def _extra(text, product, lookup):
    """Read “MAC address: aa:bb | Warranty until: 2027-01-31”."""
    values, category = {}, product.category
    known = {field.label.lower(): field for field in product.piece_fields()} if text else {}
    for part in _split(text):
        label, value = _labelled(part, [field.label for field in known.values()])
        if label and label.lower() not in known and lookup.create_missing and lookup.actor.can("catalogue.manage"):
            details = [{"id": f.pk, "label": f.label, "kind": f.kind, "required": f.required, "warn_days": f.warn_days}
                       for f in category.fields.all()]
            services.save_entry(lookup.actor, Category, category, details=[*details, {"label": label, "kind": "text"}])
            known[label.lower()] = category.fields.get(label=label)
        if label.lower() not in known:
            raise ValidationError(f"extra: “{part}” isn't a detail of the category “{category}”. Write it as "
                                  "“Name: value”, and add the name to the category first.")
        values[known[label.lower()].key] = value
    return values


# --- Attributes, versions and condition labels -----------------------------------

def _pairs(row, column, labels=()):
    """{name: value} from “Material: Leather | Weight: 200 g”."""
    found = {}
    for part in _split(row.get(column, "")):
        label, value = _labelled(part, labels)
        if not label or not value:
            raise ValidationError(f"{column}: Write “{part}” as “Name: value”, for example “Color: Green”.")
        if label.casefold() in {name.casefold() for name in found}:
            raise ValidationError(f"{column}: “{label}” is there twice.")
        found[label] = value
    return found


def _attribute_row(label, level, lookup):
    """An attribute to add to a model. One that isn't in the library yet has to be allowed."""
    known = setups.find_attribute(label)
    if known is None and not lookup.create_missing:
        raise ValidationError(f"The attribute “{label}” doesn't exist yet. Add it to an item first, or import with "
                              "“create missing” turned on.")
    kind = known.kind if known else Attribute.Kind.CHOICE if level == Level.VERSION else Attribute.Kind.TEXT
    return {"label": known.label if known else label, "kind": kind, "level": level, "required": level == Level.VERSION}


def _new_model(actor, row, lookup, **details):
    """A model that isn't here yet, with the settings that the file knows about."""
    values = _pairs(row, "attributes")
    versions = _pairs(row, "version") if row.get("version") else {}
    rows = [*(_attribute_row(label, Level.VERSION, lookup) for label in versions),
            *(_attribute_row(label, Level.ITEM, lookup) for label in values)]
    tracking = row.get("tracking", "").lower()
    if tracking not in ("", *Product.Follow.values):
        raise ValidationError(f"tracking: “{tracking}” isn't one of: {', '.join(Product.Follow.values)}.")
    batches = bool(row.get("batch") or row.get("expires"))
    if not (rows or tracking or batches):
        return services.create_product(actor, **details)
    return setups.create_product(actor, values=values, setup={
        "tracking": tracking, "attributes": rows, "batches": batches}, **details)


def _settle_model(actor, product, row, lookup):
    """Give a model that is here already the values in the column “attributes”, and what it lacks for this row."""
    own = {a.label.casefold(): a for a in product.own_attributes()}
    values = {label: value for label, value in _pairs(row, "attributes", [a.label for a in own.values()]).items()
              if label.casefold() not in own or own[label.casefold()].value != value}
    setup, changed = setups.setup_of(product), False

    def lacks(what):
        nonlocal changed
        if not lookup.create_missing and product.pk not in lookup.made:
            raise ValidationError(f"“{product}” {what}. Change that in its settings first, or import with "
                                  "“create missing” turned on.")
        changed = True

    for label in values:
        if label.casefold() not in own:
            lacks(f"has no attribute “{label}”")
            setup["attributes"].append(_attribute_row(label, Level.ITEM, lookup))
        elif own[label.casefold()].level != Level.ITEM:
            raise ValidationError(f"attributes: “{label}” isn't the same for all of “{product}”, so it doesn't belong in "
                                  "this column.")
    if row.get("version") and not product.own_attributes(Level.VERSION):
        for label in _pairs(row, "version"):
            lacks(f"has no versions by “{label}”")
            setup["attributes"].append(_attribute_row(label, Level.VERSION, lookup))
    batch = row.get("batch") or row.get("expires")
    if batch and not (product.batches or product.by_label or _has_batch(product, row)):
        lacks("doesn't keep batches")
        setup["batches"] = True
    if (name := row.get("condition")) and _condition(product, name) is None:
        if product.conditions or not product.items.exists():
            lacks(f"has no condition label “{name}”")
            setup["conditions"].append({"name": name})
        else:  # the first label would be put on everything that is there
            raise ValidationError(f"“{product}” has no condition labels yet. Add them in its settings first.")
    if changed or values:
        product = setups.change_setup(actor, product, setup, place=product.alert_place, values=values)
        product = Product.objects.select_related("category").prefetch_related("attributes__attribute").get(pk=product.pk)
    return product


def _has_batch(product, row):
    """Batches were switched off, but this one is still there."""
    return product.items.filter(batch=row.get("batch", ""), expires=_date(row)).exists()


def _condition(product, name):
    return next((c["id"] for c in product.conditions if c["name"].casefold() == name.casefold()), None)


def _date(row):
    text = row.get("expires", "")
    return setups.date.fromisoformat(setups.clean_value(Attribute(label="expires", kind="date"), text)) if text else None


def find_version(actor, product, text, may_create=True):
    """The version that “Color: Green”, or only “Green”, means. Also for the command line."""
    splitting = {own.label: own for own in product.own_attributes(Level.VERSION)}
    if not text or not splitting:
        if text:
            raise ValidationError(f"version: “{product}” has no versions.")
        return None
    found = next((v for v in product.variants.all() if v.name.casefold() == text.casefold()), None)
    if found:
        return found
    if len(splitting) == 1:
        [(label, own)] = splitting.items()
        start, value = _labelled(text, splitting)
        if start.casefold() != label.casefold() and setups.find_attribute(start):
            raise ValidationError(f"version: The versions of “{product}” are made by “{label}”, not by “{start}”.")
        given = {own.key: (value if start.casefold() == label.casefold() else text).replace("\\|", "|")}
    else:
        pairs = {label.casefold(): value for label, value in (_labelled(part, splitting) for part in _split(text))}
        needed = {label.casefold() for label, own in splitting.items() if own.required}
        if not needed <= set(pairs) <= {label.casefold() for label in splitting}:
            raise ValidationError(f"version: Write it as “{' | '.join(f'{label}: …' for label in splitting)}”.")
        given = {own.key: pairs.get(label.casefold(), "") for label, own in splitting.items()}
    given = {own.key: setups.clean_value(own, given[own.key]) for own in splitting.values()}
    found = setups._same_version(product, given)
    if found is None and not may_create:
        name = ", ".join(own.show(given[own.key]) for own in splitting.values() if given[own.key])
        raise ValidationError(f"“{product}” has no version “{name}” yet. Add it first, or import with “create missing” "
                              "turned on.")
    return found or setups.version_for(actor, product, given)


# What tells the amounts of one model apart. An empty cell means none, or the usual label. Without the column,
# as in files from before 1.7, that is only a guess, so then there may be no other kinds.
Kind = namedtuple("Kind", "variant condition batch expires")


def _kind(item):
    # The label of something that isn't counted is how it is now, not another amount.
    return Kind(item.variant_id, None if item.product.by_label else item.condition, item.batch, item.expires)


def _same_kind(product, items, row, wanted):
    """The amounts that this row is about."""
    if same := [item for item in items if _kind(item) == wanted]:
        return same
    said = [n for n, column in enumerate(("version", "condition", "batch", "expires")) if column in row]
    fits = [item for item in items if all(_kind(item)[n] == wanted[n] for n in said)]
    if len({_kind(item) for item in fits}) > 1:
        raise ValidationError(f"There are several amounts of “{product}”. Say which one this is, in the columns “version”, "
                              "“condition”, “batch” and “expires”.")
    return fits


def _find_model(row, category, lookup):
    """The model this row is about, or None.

    Best is the same brand and unit. Otherwise the only one with this name and numbers will do,
    so that a file can add a brand; but not if this file already has a row for that one, because
    then the two are different on purpose.
    """
    numbers = {f"{f}__iexact": row[f] for f in ("model_number", "part_number") if f in row}
    alike = list(Product.objects.filter(category=category, name__iexact=row["name"], **numbers).order_by("pk"))
    for product in alike:
        if row.get("manufacturer", product.manufacturer).lower() == product.manufacturer.lower() \
                and (row.get("unit") or product.unit).lower() == product.unit.lower():
            return product
    return alike[0] if len(alike) == 1 and alike[0].pk not in lookup.models else None


def _is_template(row, category):
    """An older export has a row for every model that nobody had. The update to 1.7 made templates of those."""
    if any(row.get(name) for name in ("piece", "serial_number", "notes", "piece_description", "extra", "version", "condition")):
        return False
    given = [name for name in Product.IDENTITY if row.get(name)]
    return any(all(template.details.get(name, "").casefold() == row[name].casefold() for name in given)
               for template in Template.objects.filter(category=category, details__name__iexact=row["name"]))


def _find_item(row, product, groups, location, lookup, wanted):
    """The record this row is about, or None."""
    def free(items):
        items = [i for i in items if (i.pk, location.pk if location else None) not in lookup.used]
        return sorted(items, key=lambda i: (i.notes != row.get("notes", i.notes), i.pk))

    mine = product.items.active()
    if "owner" in row and not row.get("piece"):  # what belongs to a person is never mixed with the company's
        owner = _owner(row)
        mine = mine.filter(owner=owner["owner"], **({} if owner["owner"] else {"owner_name__iexact": owner["owner_name"]}))
    if row.get("piece"):
        return mine.filter(number=_whole_number(row, "piece")).first()
    if row.get("serial_number"):
        return next(iter(free(mine.filter(serial_number__iexact=row["serial_number"]))), None)
    amounts = [item for item in mine.filter(number=None, serial_number="").prefetch_related("groups")]
    for item in amounts:
        item.product = product
    counted = _same_kind(product, amounts, row, wanted)
    if not counted and len(amounts) == 1 and product.pk not in lookup.models and all(
            old in (None, "", new) for old, new in zip(_kind(amounts[0]), wanted, strict=True)):
        counted = amounts  # the file says for the first time which version or batch this is
    counted = free(counted)
    if groups is None:
        same = counted
    else:
        same = [i for i in counted if set(i.groups.all()) == set(groups)]
        if not same and len(counted) == 1 and product.pk not in lookup.models:
            same = counted  # the file puts it in other groups
    if not same and product.pk not in lookup.models and mine.pieces().exists():
        raise ValidationError(f"“{product}” is followed piece by piece. Say which piece this is, in the column "
                              "“piece” or “serial_number”.")
    return same[0] if same else None


def _owner(row):
    """A username, or the name of somebody without an account. Empty means the company."""
    text = row.get("owner", "")
    user = User.objects.filter(username__iexact=text).first() if text else None
    return {"owner": user, "owner_name": "" if user else text[:120]}


def _import_row(actor, row, lookup):
    if not row["name"]:
        raise ValidationError("name: This field is required.")
    quantity, low = _whole_number(row, "quantity", 0 if row.get("condition") else None), _whole_number(row, "low_stock_at")
    category = lookup.category(row["category"])
    groups = lookup.groups(row, category)
    location = None if quantity == 0 and not row["room"] else lookup.location(
        row["room"], row.get("cabinet", ""), row.get("spot", ""))
    serial, about = row.get("serial_number", ""), row.get("description", "")

    product = _find_model(row, category, lookup)
    found = product is not None
    if not found and quantity == 0 and location is None and _is_template(row, category):
        return "unchanged"
    if not found:
        product = _new_model(actor, row, lookup, category=category, name=row["name"], low_stock_at=low, **{
            f: row[f] for f in ("manufacturer", "model_number", "part_number", "unit", "description") if row.get(f)})
        lookup.made.add(product.pk)
    start = product.version
    prefetch_related_objects([product], "attributes__attribute")
    product = _settle_model(actor, product, row, lookup)
    extra = _extra(row.get("extra", ""), product, lookup)
    quantity, condition = _by_label(product, row, quantity)
    if quantity and location is None:
        raise ValidationError("room: This field is required.")
    variant = find_version(actor, product, row.get("version", ""), lookup.create_missing or product.pk in lookup.made)
    wanted = Kind(variant.pk if variant else None, None if product.by_label else condition or product.first_condition(),
                  row.get("batch", ""), _date(row))
    item = _find_item(row, product, groups, location, lookup, wanted) if found else None
    before = (start, item.version if item else None)
    seen = product.pk in lookup.models
    lookup.models.add(product.pk)

    own = {f: row[c] for f, c in (("notes", "notes"), ("description", "piece_description")) if row.get(c)}
    if found:
        shared = {f: row[f] for f in ("manufacturer", "unit") if row.get(f)}
        if about and about not in (product.description, item.description if item else ""):
            # In 1.3 every item had its own description. The first one is the model's, others stay with their piece.
            (own if seen or (item and item.description) else shared)["description"] = about
        if low is not None:
            shared["low_stock_at"] = max(low, product.low_stock_at or 0) if seen else low
        shared = {f: v for f, v in shared.items() if str(v).lower() != str(getattr(product, f)).lower()
                  or f == "description"}
        if shared:
            product = services.update_product(actor, product, **shared)
    if extra:
        own["extra"] = extra
    if groups is not None:
        own["groups"] = groups
    own.update({name: value for name, value in (("batch", wanted.batch), ("expires", wanted.expires)) if value})

    if item is None:
        if location is None and not serial and not row.get("piece") and not any([*own.values(), variant, condition]):
            return "unchanged" if found and product.version == before[0] else "updated" if found else "created"
        if variant is None and product.own_attributes(Level.VERSION) \
                and not (lookup.create_missing or product.pk in lookup.made):
            raise ValidationError(f"version: Say which version of “{product}” this is.")
        number = _whole_number(row, "piece")
        piece = bool(number) or bool(
            serial and quantity <= 1 and (not _taken(serial) or not _is_older(row) or category.serial_numbers == "required"))
        item = services.create_item(actor, product=product, serial_number=serial, piece=piece, number=number, **_owner(row),
                                    stock=[(location, quantity)] if location else [], variant=variant,
                                    condition=condition or "", **own)
        lookup.used.add((item.pk, location.pk if location else None))
        return "created"
    if row.get("piece") and serial:
        own["serial_number"] = serial
    stock = {s.location: s.quantity for s in Stock.objects.filter(item=item).select_related("location")}
    if location:
        if item.is_piece and quantity:
            stock = dict.fromkeys(stock, 0)  # one piece can't be in two places: this is where it is now
        stock[location] = quantity
    lookup.used.add((item.pk, location.pk if location else None))
    if variant and item.variant_id != variant.pk:
        item = services.set_variant(actor, item, variant)
    item = services.update_item(actor, item, stock=list(stock.items()), **own)
    if condition and item.condition != condition and (quantity or not product.by_label):
        item = services.set_condition(actor, item, condition)
    return "unchanged" if (Product.objects.get(pk=product.pk).version, item.version) == before else "updated"


def _by_label(product, row, quantity):
    """(quantity, id of the condition label). Something that only has a label is somewhere or not, and nobody counts it."""
    condition = _condition(product, row["condition"]) if row.get("condition") else None
    if not product.by_label:
        if row["quantity"] == "":
            raise ValidationError("quantity: This field is required.")
        return quantity, condition
    here = condition and product.condition(condition)["meaning"] != "none"
    if row["quantity"] == "":
        return int(bool(here)), condition
    if quantity and condition and not here:
        raise ValidationError(f"“{row['condition']}” means that there is nothing, so the quantity has to be 0.")
    return min(quantity, 1), condition


def _is_older(row):
    return "group" in row or "type" in row


def _taken(serial):
    """Before 1.4 the same serial number could be on several items, often nonsense such as “n/a”."""
    return Item.objects.pieces().filter(serial_number__iexact=serial).exists()
