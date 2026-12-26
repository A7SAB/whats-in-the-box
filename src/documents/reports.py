"""Working out what goes into a report. The layout itself is in templates/pdf/report.html."""
from dataclasses import dataclass, field
from types import SimpleNamespace

from django.db.models import Prefetch
from django.db.models.functions import Lower
from django.utils import timezone

from inventory.models import Item, Loan, ProductAttribute
from inventory.search import condition_now, none_label

from .render import photo_picture

MAX_ITEMS = 1000
MAX_PHOTOS = 200
MAX_OWN_COLUMNS = 6  # with more details than this, they share one column

# key, label on the tick list, ticked at first
DETAILS = [
    ("category", "Category", True), ("groups", "Groups", False), ("version", "Version", True),
    ("quantity", "Quantity", True), ("condition", "Condition", True), ("batch", "Batch and expiry date", True),
    ("locations", "Locations", True),
    ("manufacturer", "Brand", True), ("model_number", "Model number", True),
    ("part_number", "Part number", False), ("serial_number", "Serial number", True),
    ("extra", "Other details and attributes", True), ("description", "Description", False),
    ("owner", "Owner, for personal things", True), ("loans", "In use by", False),
    ("low_stock_at", "Warning level", False), ("notes", "Notes", False),
    ("created_at", "Date added", False), ("updated_at", "Last modified", False), ("photo", "Photo", False),
]
LABELS = {"extra": "Other details", "loans": "In use by", "owner": "Owner", "batch": "Batch", "low_stock_at": "Warn at",
          "created_at": "Added", "updated_at": "Modified", **{k: label for k, label, _ in DETAILS if k in {
              "category", "groups", "version", "quantity", "condition", "locations", "manufacturer", "model_number",
              "part_number", "serial_number", "description", "notes", "photo"}}}
GROUPINGS = [("category", "Category"), ("model", "Model"), ("group", "Group"), ("location", "Location"),
             ("none", "Don't group")]


@dataclass
class Section:
    title: str
    columns: list = field(default_factory=list)  # [(key, label)]
    rows: list = field(default_factory=list)  # [{"item", "cells": [(key, label, value)], "photo"}]
    units: int = 0


def _text(item, key, place=None):
    if key == "category":
        return item.category.name
    if key == "groups":
        return ", ".join(g.name for g in item.groups.all())
    if key == "description":
        return "\n".join(filter(None, [item.product.description, item.description]))
    if key == "version":
        return item.variant.name if item.variant else ""
    if key == "condition":
        return (condition_now(item) or {"name": ""})["name"]
    if key == "batch":
        return ", ".join(filter(None, [item.batch, item.expires and f"expires {item.expires:%d %b %Y}"]))
    if key == "low_stock_at" and item.variant and item.variant.low_stock_at is not None:
        return str(item.variant.low_stock_at)
    if key == "quantity" and item.product.by_label:
        return ""  # nobody counts it; the condition says it all
    if key == "quantity":
        amount = place.quantity if place else sum(s.quantity for s in item.stock.all())
        return f"{amount:,} {item.unit}"
    if key == "locations":
        rows = [s for s in item.stock.all() if s.quantity]
        if item.with_owner:
            return "With its owner"
        if not rows:
            return "In use" if any(not loan.for_good for loan in item.open_loans) else "Given out" if item.open_loans else ""
        numbers = len(rows) > 1 and not item.product.by_label
        return "\n".join(f"{s.location} ({s.quantity:,})" if numbers else str(s.location) for s in rows)
    if key == "extra":
        return "\n".join(f"{f.label}: {v}" for f, v in _details(item))
    if key == "loans":
        return "\n".join(f"{loan.quantity} × {loan.held_by if loan.named else 'someone'}"
                         + (f", back by {loan.due:%d %b %Y}" if loan.due else "") for loan in item.open_loans)
    if key == "owner":
        return item.owned_by
    if key in ("created_at", "updated_at"):
        return f"{getattr(item, key):%d %b %Y}"
    value = getattr(item, key)
    return "" if value is None else str(value)


def _details(item):
    """What the category and the model say about it: [(field or attribute, value)]."""
    return [*item.shown_details(),
            *((a, a.shown) for a in item.product.own_attributes(ProductAttribute.Level.ITEM) if a.value)]


def _own_columns(rows, kind):
    """A column for each detail that a section uses, but no more than fit on the paper."""
    if not kind:
        return [("extra", LABELS["extra"])]
    used = {f.key: f.label for item, _ in rows for f, _ in _details(item)}
    first = [f.key for f in kind.fields.all() if f.key in used]
    keys = [*first, *sorted(used.keys() - set(first), key=lambda k: used[k].lower())]
    return [(f"x_{key}", used[key]) for key in keys] if len(keys) <= MAX_OWN_COLUMNS else [("extra", LABELS["extra"])]


def _units(item, place=None):
    """What counts as the company's stock. Nobody counts what only has a label."""
    if item.is_personal or item.product.by_label:
        return 0
    return place.quantity if place else sum(s.quantity for s in item.stock.all())


def _load(ids, actor):
    items = list(Item.objects.filter(pk__in=ids[:MAX_ITEMS]).with_product()
                 .prefetch_related("stock__location", "product__category__fields", "groups", "attachments",
                                   "product__attributes__attribute",
                                   Prefetch("loans", Loan.objects.open().select_related("holder"), to_attr="open_loans"))
                 .order_by(Lower("product__name"), "product", Lower("variant__name"), "number", "id"))
    for item in items:
        for loan in item.open_loans:
            loan.named = loan.shown_to(actor)
    return items


def _split(items, group_by):
    """[(title, [(item, place)], category or None)]"""
    groups = {}
    for item in items:
        if group_by == "category":
            name = item.category.name
            groups.setdefault((name.lower(), name, item.category), []).append((item, None))
        elif group_by == "model":
            product = item.product
            title = " ".join(filter(None, [product.name, product.model_number and f"({product.model_number})"]))
            groups.setdefault((f"{title.lower()} {product.pk}", title, item.category), []).append((item, None))
        elif group_by == "group":  # in two groups means on two lists
            for name in [g.name for g in item.groups.all()] or [""]:
                groups.setdefault((name.lower() or "\uffff", name or "In no group", None), []).append((item, None))
        elif group_by == "location":
            for place in item.stock.all():
                if place.quantity:
                    name = str(place.location)
                    groups.setdefault((name.lower(), name, None), []).append((item, place))
            if not any(p.quantity for p in item.stock.all()):
                groups.setdefault(("\uffff", "Not in stock", None), []).append((item, None))
        else:
            groups.setdefault(("", "", None), []).append((item, None))
    return [(key[1], rows, key[2]) for key, rows in sorted(groups.items(), key=lambda g: g[0][0])]


def build(ids, options, actor):
    """Sections shaped to their contents: each category gets its own columns, and
    a column that would be empty for a whole section is left out."""
    chosen = [key for key, _, _ in DETAILS if key in options["details"]]
    items = _load(ids, actor)
    sections, photos = [], 0
    for title, rows, kind in _split(items, options["group_by"]):
        keys = [k for k in chosen if k not in ("photo", "extra")]
        if options["group_by"] == "location":
            keys = [k for k in keys if k != "locations"]
        columns = [(k, LABELS[k]) for k in keys]
        if "extra" in chosen:
            own = _own_columns(rows, kind)
            at = next((i + 1 for i, (k, _) in enumerate(columns) if k == "serial_number"), len(columns))
            columns[at:at] = own
        section = Section(title)
        for item, place in rows:
            own_values = {f"x_{f.key}": value for f, value in _details(item)}
            values = {k: own_values.get(k, "") if k.startswith("x_") else _text(item, k, place) for k, _ in columns}
            photo = ""
            if "photo" in chosen and photos < MAX_PHOTOS:
                first = next((a for a in item.attachments.all() if a.is_image), None)
                if first:
                    photo, photos = photo_picture(first), photos + 1
            section.rows.append({"item": item, "values": values, "photo": photo})
            section.units += _units(item, place)
        section.columns = [(k, label) for k, label in columns if any(r["values"][k] for r in section.rows)]
        for row in section.rows:
            row["cells"] = [(k, label, row["values"][k]) for k, label in section.columns]
        section.has_photos = any(r["photo"] for r in section.rows)
        sections.append(section)
    return items, sections


def orientation(sections, options):
    if options["orientation"] != "auto":
        return options["orientation"]
    if options["layout"] == "cards":
        return "portrait"
    widest = max((len(s.columns) + (1 if s.has_photos else 0) for s in sections), default=0)
    return "landscape" if widest > 5 else "portrait"


# --- Who has what -------------------------------------------------------------

SHOWN = [("use", "In use, coming back"), ("given", "Given out for good"), ("both", "Both")]
HOLDER_GROUPS = [("person", "Person"), ("category", "Category"), ("none", "Don't group")]


def build_holders(options):
    """(number of entries, sections). Personal things of people aren't the company's business unless somebody has them."""
    loans = {"use": Loan.objects.in_use(), "given": Loan.objects.given()}.get(options["show"], Loan.objects.open())
    groups = {}
    for loan in loans.with_people().order_by(Lower("item__product__name"), "item__number", "lent_at"):
        title = {"person": loan.held_by, "category": loan.item.category.name}.get(options["group_by"], "")
        groups.setdefault((title.lower(), title), []).append(loan)
    sections, count = [], 0
    for (_, title), found in sorted(groups.items(), key=lambda g: g[0]):
        section = Section(title)
        for loan in found:
            values = [
                ("quantity", "Quantity", f"{loan.quantity:,} {loan.item.unit}"),
                ("serial_number", "Serial number", loan.item.serial_number),
                ("person", "Who has it", "" if options["group_by"] == "person" else loan.held_by),
                ("since", "Since", f"{timezone.localtime(loan.lent_at):%d %b %Y}"),
                ("note", "What for", loan.note),
                ("due", "Back by", "Not coming back" if loan.for_good else f"{loan.due:%d %b %Y}" if loan.due else ""),
                ("source", "Belongs in", "" if loan.for_good else str(loan.source or f"With {loan.item.owned_by}"))]
            section.rows.append({"item": SimpleNamespace(name=str(loan.item)), "photo": "", "all": values})
            section.units += loan.quantity
        used = [key for at, (key, _, _) in enumerate(section.rows[0]["all"]) if any(r["all"][at][2] for r in section.rows)]
        section.columns = [(key, label) for key, label, _ in section.rows[0]["all"] if key in used]
        for row in section.rows:
            row["cells"] = [cell for cell in row["all"] if cell[0] in used]
        section.has_photos = False
        sections.append(section)
        count += len(section.rows)
    return count, sections


# --- What to buy ----------------------------------------------------------------

SHOPPING = [("version", "Version"), ("left", "Left"), ("low_stock_at", "Warn at"), ("manufacturer", "Brand"),
            ("model_number", "Model number"), ("part_number", "Part number")]


def shopping_rows(alerts):
    """[(what, {key of SHOPPING: text})]"""
    rows = []
    for alert in alerts:
        product = alert.product
        left = alert.label or (none_label(product) if product.by_label else f"{alert.left:,} {product.unit}".strip())
        rows.append((product.name, {
            "version": alert.variant.name if alert.variant else "", "left": left,
            "low_stock_at": "" if alert.at is None else str(alert.at), "manufacturer": product.manufacturer,
            "model_number": product.model_number, "part_number": product.part_number}))
    return rows


def build_shopping(alerts):
    """One section for the same layout as the other reports."""
    rows = shopping_rows(alerts)
    section = Section("", columns=[(key, label) for key, label in SHOPPING if any(values[key] for _, values in rows)])
    section.rows = [{"item": SimpleNamespace(name=name), "photo": "",
                     "cells": [(key, label, values[key]) for key, label in section.columns]} for name, values in rows]
    section.has_photos = False
    return section
