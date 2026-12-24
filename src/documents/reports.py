"""Working out what goes into a report. The layout itself is in templates/pdf/report.html."""
from dataclasses import dataclass, field

from django.db.models import Prefetch
from django.db.models.functions import Lower

from inventory.models import Item, Loan

from .render import photo_picture

MAX_ITEMS = 1000
MAX_PHOTOS = 200

# key, label on the tick list, ticked at first
DETAILS = [
    ("category", "Category", True), ("groups", "Groups", False), ("quantity", "Quantity", True),
    ("locations", "Locations", True),
    ("manufacturer", "Brand", True), ("model_number", "Model number", True),
    ("part_number", "Part number", False), ("serial_number", "Serial number", True),
    ("extra", "Extra details of the category", True), ("description", "Description", False),
    ("loans", "Who has it on loan", False), ("low_stock_at", "Warning level", False), ("notes", "Notes", False),
    ("created_at", "Date added", False), ("updated_at", "Last modified", False), ("photo", "Photo", False),
]
LABELS = {"extra": "Other details", "loans": "On loan to", "low_stock_at": "Warn at",
          "created_at": "Added", "updated_at": "Modified", **{k: label for k, label, _ in DETAILS if k in {
              "category", "groups", "quantity", "locations", "manufacturer", "model_number", "part_number",
              "serial_number", "description", "notes", "photo"}}}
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
    if key == "quantity":
        amount = place.quantity if place else sum(s.quantity for s in item.stock.all())
        return f"{amount:,} {item.unit}"
    if key == "locations":
        rows = [s for s in item.stock.all() if s.quantity]
        if not rows:
            return "On loan" if item.open_loans else ""
        return "\n".join(f"{s.location} ({s.quantity:,})" if len(rows) > 1 else str(s.location) for s in rows)
    if key == "extra":
        return "\n".join(f"{f.label}: {v}" for f, v in item.shown_details())
    if key == "loans":
        return "\n".join(f"{loan.quantity} × {loan.person}" + (f", due {loan.due:%d %b %Y}" if loan.due else "")
                         for loan in item.open_loans)
    if key in ("created_at", "updated_at"):
        return f"{getattr(item, key):%d %b %Y}"
    value = getattr(item, key)
    return "" if value is None else str(value)


def _load(ids):
    return list(Item.objects.filter(pk__in=ids[:MAX_ITEMS]).with_product()
                .prefetch_related("stock__location", "product__category__fields", "groups", "attachments",
                                  Prefetch("loans", Loan.objects.open(), to_attr="open_loans"))
                .order_by(Lower("product__name"), "product", "number", "id"))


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


def build(ids, options):
    """Sections shaped to their contents: each category gets its own columns, and
    a column that would be empty for a whole section is left out."""
    chosen = [key for key, _, _ in DETAILS if key in options["details"]]
    items = _load(ids)
    sections, photos = [], 0
    for title, rows, kind in _split(items, options["group_by"]):
        keys = [k for k in chosen if k not in ("photo", "extra")]
        if options["group_by"] == "location":
            keys = [k for k in keys if k != "locations"]
        columns = [(k, LABELS[k]) for k in keys]
        if "extra" in chosen:
            own = [(f"x_{f.key}", f.label) for f in kind.fields.all()] if kind else [("extra", LABELS["extra"])]
            at = next((i + 1 for i, (k, _) in enumerate(columns) if k == "serial_number"), len(columns))
            columns[at:at] = own
        section = Section(title)
        for item, place in rows:
            own_values = {f"x_{f.key}": value for f, value in item.shown_details()}
            values = {k: own_values.get(k, "") if k.startswith("x_") else _text(item, k, place) for k, _ in columns}
            photo = ""
            if "photo" in chosen and photos < MAX_PHOTOS:
                first = next((a for a in item.attachments.all() if a.is_image), None)
                if first:
                    photo, photos = photo_picture(first), photos + 1
            section.rows.append({"item": item, "values": values, "photo": photo})
            section.units += place.quantity if place else sum(s.quantity for s in item.stock.all())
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
