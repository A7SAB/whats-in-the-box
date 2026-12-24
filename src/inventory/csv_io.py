"""CSV import and export."""
import csv
import io

from django.core.exceptions import ValidationError
from django.db import transaction

from audit.log import record

from . import services
from .models import Category, Group, Item, ItemType, Location, Stock

COLUMNS = ["name", "category", "group", "type", "description", "quantity", "unit", "room", "spot", "manufacturer",
           "model_number", "part_number", "serial_number", "low_stock_at", "notes", "extra"]
REQUIRED = {"name", "category", "quantity", "room"}
TEXT = ["description", "unit", "manufacturer", "model_number", "part_number", "serial_number", "notes"]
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


def export_csv(actor, stream, items=None):
    """One row per item and location, in the same layout the import reads."""
    actor.require("inventory.export")
    items = Item.objects.active() if items is None else items
    writer = csv.writer(stream)
    writer.writerow(COLUMNS)
    count = 0
    query = items.select_related("group__category", "type").prefetch_related("stock__location", "type__fields")
    for item in query.iterator(chunk_size=500):
        count += 1
        for stock in list(item.stock.all()) or [None]:
            writer.writerow([_guard(v) for v in (
                item.name, item.group.category.name, item.group.name, item.type.name, item.description,
                stock.quantity if stock else 0, item.unit,
                stock.location.room if stock else "", stock.location.spot if stock else "",
                item.manufacturer, item.model_number, item.part_number, item.serial_number,
                item.low_stock_at, item.notes,
                " | ".join(f"{field.label}: {value}" for field, value in item.extra_details()))])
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

    Rows describing the same item (name, group, model, part and serial number)
    become one item with several locations. If the item already exists, its
    quantity at that location is replaced and non-empty columns are updated.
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
    unknown = [h for h in headers if h and h not in COLUMNS]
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
        for category in Category.objects.all():
            self.known["category", category.name.lower()] = category
        for group in Group.objects.select_related("category"):
            self.known["group", group.category_id, group.name.lower()] = group
        for location in Location.objects.all():
            self.known["location", location.room.lower(), location.spot.lower()] = location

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

    def group(self, category_name, group_name):
        if not category_name:
            raise ValidationError("category: This field is required.")
        group_name = group_name or "General"
        category = self._get(("category", category_name.lower()), f"Category “{category_name}”",
                             lambda: services.save_entry(self.actor, Category, name=category_name))
        key = ("group", category.pk, group_name.lower())
        if key not in self.known:
            existing = Group.objects.filter(category=category, name__iexact=group_name).first()
            if existing:
                self.known[key] = existing
                self.new.append(key)
        return self._get(key, f"Group “{group_name}” in {category}",
                         lambda: services.save_entry(self.actor, Group, category=category, name=group_name))

    def location(self, room, spot):
        if not room:
            raise ValidationError("room: This field is required.")
        label = f"{room}, {spot}" if spot else room
        return self._get(("location", room.lower(), spot.lower()), f"Location “{label}”",
                         lambda: services.save_entry(self.actor, Location, room=room, spot=spot))


def _whole_number(row, column, blank=None):
    value = row.get(column, "")
    if value == "":
        if blank is None and column == "quantity":
            raise ValidationError("quantity: This field is required.")
        return blank
    if not value.isascii() or not value.isdigit():
        raise ValidationError(f"{column}: “{value}” is not a whole number.")
    return int(value)


def _extra(text, kind):
    """Read “MAC address: aa:bb | Warranty until: 2027-01-31”."""
    values = {}
    known = {field.label.lower(): field.key for field in kind.fields.all()} if text else {}
    for part in filter(None, (p.strip() for p in text.split("|"))):
        label, colon, value = part.partition(":")
        if not colon or label.strip().lower() not in known:
            raise ValidationError(f"extra: “{part}” isn't a detail of the type “{kind}”. Write it as “Name: value”.")
        values[known[label.strip().lower()]] = value.strip()
    return values


def _import_row(actor, row, lookup):
    if not row["name"]:
        raise ValidationError("name: This field is required.")
    quantity, low = _whole_number(row, "quantity"), _whole_number(row, "low_stock_at")
    group = lookup.group(row["category"], row.get("group", ""))
    location = lookup.location(row["room"], row.get("spot", ""))
    given = {name: row[name] for name in TEXT if row.get(name)}
    if low is not None:
        given["low_stock_at"] = low
    kind = None
    if row.get("type"):
        kind = ItemType.objects.active().filter(name__iexact=row["type"]).first()
        if kind is None:
            raise ValidationError(f"type: There is no object type called “{row['type']}”.")
        given["type"] = kind
    match = Item.objects.active().filter(
        name__iexact=row["name"], group=group,
        **{f"{f}__iexact": row.get(f, "") for f in ("model_number", "part_number", "serial_number")})
    item = match.first()
    extra = _extra(row.get("extra", ""), kind or (item.type if item else services.general_type()))
    if extra:
        given["extra"] = extra
    if item is None:
        services.create_item(actor, name=row["name"], group=group, stock=[(location, quantity)], **given)
        return "created"
    old_version = item.version
    stock = {s.location: s.quantity for s in Stock.objects.filter(item=item).select_related("location")}
    stock[location] = quantity
    item = services.update_item(actor, item, stock=list(stock.items()), **given)
    return "updated" if item.version != old_version else "unchanged"
