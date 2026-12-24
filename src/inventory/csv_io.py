"""CSV import and export."""
import csv
import io

from django.core.exceptions import ValidationError
from django.db import transaction

from accounts.models import User
from audit.log import record

from . import services
from .models import Category, Group, Item, Location, Product, Stock

COLUMNS = ["name", "category", "groups", "description", "quantity", "unit", "room", "cabinet", "spot", "manufacturer",
           "model_number", "part_number", "piece", "serial_number", "low_stock_at", "notes", "piece_description", "extra",
           "owner"]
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
]
MAX_ROWS = 20_000
_FORMULA = ("=", "+", "-", "@", "\t", "\r")


class ImportFailed(ValidationError):
    """Carries every problem found, each with its row number."""


def _guard(value):
    """Stop spreadsheet programs from running a cell as a formula."""
    text = "" if value is None else str(value)
    return f"'{text}" if text.startswith(_FORMULA) else text


def _unguard(value):
    text = (value or "").strip()
    return text[1:] if text.startswith("'") and text[1:].startswith(_FORMULA) else text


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
            product.name, product.category.name, " | ".join(g.name for g in item.groups.all()) if item else "",
            product.description, stock.quantity if stock else 0, product.unit,
            stock.location.room if stock else "", stock.location.cabinet if stock else "",
            stock.location.spot if stock else "",
            product.manufacturer, product.model_number, product.part_number, item.number if item else None,
            item.serial_number if item else "", product.low_stock_at, item.notes if item else "",
            item.description if item else "",
            " | ".join(f"{field.label}: {value}" for field, value in item.extra_details()) if item else "",
            (item.owner.username if item.owner_id else item.owner_name) if item else "")])

    query = items.with_product().prefetch_related("stock__location", "groups", "product__category__fields")
    for item in query.iterator(chunk_size=500):
        count += 1
        for stock in list(item.stock.all()) or [None]:
            write(item.product, item, stock)
    for product in empty.select_related("category") if empty is not None else []:
        count += 1
        write(product)
    record(actor, "inventory.exported", note=f"{count} items")
    return count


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
            names = [name.strip() for name in row["groups"].split("|") if name.strip()]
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


def _extra(text, category, lookup):
    """Read “MAC address: aa:bb | Warranty until: 2027-01-31”."""
    values = {}
    known = {field.label.lower(): field.key for field in category.fields.all()} if text else {}
    for part in filter(None, (p.strip() for p in text.split("|"))):
        label, colon, value = part.partition(":")
        label = label.strip()
        if colon and label.lower() not in known and lookup.create_missing and lookup.actor.can("catalogue.manage"):
            details = [{"id": f.pk, "label": f.label, "kind": f.kind, "required": f.required}
                       for f in category.fields.all()]
            services.save_entry(lookup.actor, Category, category, details=[*details, {"label": label, "kind": "text"}])
            known[label.lower()] = category.fields.get(label=label).key
        if not colon or label.lower() not in known:
            raise ValidationError(f"extra: “{part}” isn't a detail of the category “{category}”. Write it as "
                                  "“Name: value”, and add the name to the category first.")
        values[known[label.lower()]] = value.strip()
    return values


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


def _find_item(row, product, groups, location, lookup):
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
    counted = free(mine.filter(number=None, serial_number="").prefetch_related("groups"))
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
    quantity, low = _whole_number(row, "quantity"), _whole_number(row, "low_stock_at")
    category = lookup.category(row["category"])
    groups = lookup.groups(row, category)
    location = None if quantity == 0 and not row["room"] else lookup.location(
        row["room"], row.get("cabinet", ""), row.get("spot", ""))
    extra = _extra(row.get("extra", ""), category, lookup)
    serial, about = row.get("serial_number", ""), row.get("description", "")

    product = _find_model(row, category, lookup)
    found = product is not None
    if not found:
        product = services.create_product(actor, category=category, name=row["name"], low_stock_at=low, **{
            f: row[f] for f in ("manufacturer", "model_number", "part_number", "unit", "description") if row.get(f)})
    item = _find_item(row, product, groups, location, lookup) if found else None
    before = (product.version, item.version if item else None)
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

    if item is None:
        if location is None and not serial and not row.get("piece") and not any(own.values()):
            return "unchanged" if found and product.version == before[0] else "updated" if found else "created"
        number = _whole_number(row, "piece")
        piece = bool(number) or bool(
            serial and quantity <= 1 and (not _taken(serial) or not _is_older(row) or category.serial_numbers == "required"))
        item = services.create_item(actor, product=product, serial_number=serial, piece=piece, number=number, **_owner(row),
                                    stock=[(location, quantity)] if location else [], **own)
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
    item = services.update_item(actor, item, stock=list(stock.items()), **own)
    return "unchanged" if (Product.objects.get(pk=product.pk).version, item.version) == before else "updated"


def _is_older(row):
    return "group" in row or "type" in row


def _taken(serial):
    """Before 1.4 the same serial number could be on several items, often nonsense such as “n/a”."""
    return Item.objects.pieces().filter(serial_number__iexact=serial).exists()
