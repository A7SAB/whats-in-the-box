"""Turning models that nobody ever had into templates.

Until 1.7 a list to choose from was made of models without a single record. Those are templates now.
Used by migration 0018 and when an inventory backup from before 1.7 is restored, so both give the same
result. Like the step to 1.4 it works on plain rows, as Django's serializers write them, and never looks
at the current models. Don't change it when those change; add a next step instead.

A model with a record keeps everything: also one that is archived, lent, personal or at zero. So does a
model that had pieces once, which its next number tells. Nothing is thrown away: the details are in the
template, and all of them, with the usual place, are in the audit log.
"""
from collections import Counter
from urllib.parse import parse_qsl, urlencode

DETAILS = ["name", "manufacturer", "model_number", "part_number", "unit", "description"]
WORDS = {"manufacturer": "brand", "model_number": "model number", "part_number": "part number"}
MOST = 1_000_000_000  # for the number of an alert in a template


def _setup(low):
    """Everything as the category says, written out as setups.clean_setup did in 1.7."""
    return {"tracking": "", "comes_back": None,
            "alert": {"on": True, "at": None if low is None else min(low, MOST), "scope": "total"},
            "conditions": [], "attributes": [], "batches": False, "expiry_days": None, "check_days": None, "locks": []}


def upgrade(rows):
    """Returns (new rows, notes for the audit log, {number of a model that is gone: its name}).

    A note is (action, table, number, name, changes, text).
    """
    tables = {}
    for row in rows:
        tables.setdefault(row["model"].removeprefix("inventory."), {})[row["pk"]] = row["fields"]
    had = {item["product"] for item in tables.get("item", {}).values()}
    products, categories = tables.get("product", {}), tables.get("category", {})
    empty = {pk: fields for pk, fields in sorted(products.items()) if pk not in had and fields.get("next_number", 1) == 1}
    templates = tables.get("template", {})
    names = _names(empty, {(t["category"], t["name"].casefold()) for t in templates.values()})
    made, notes = [], []
    for number, (pk, fields) in enumerate(empty.items(), max(templates, default=0) + 1):
        category, place = categories[fields["category"]], tables.get("location", {}).get(fields["usual_location"])
        details = {name: fields[name].strip() for name in DETAILS if fields[name].strip()}
        made.append({"model": "inventory.template", "pk": number, "fields": {
            "name": names[pk], "category": fields["category"], "details": details, "setup": _setup(fields["low_stock_at"]),
            "image": fields["image"], "is_archived": category["is_archived"], "version": 1,
            **{name: fields[name] for name in ("created_at", "updated_at", "created_by", "updated_by")}}})
        words = {"category": category["name"], **{WORDS.get(name, name): value for name, value in details.items()},
                 "usual location": ", ".join(filter(None, (place[k] for k in ("room", "cabinet", "spot")))) if place else "",
                 "warns at": fields["low_stock_at"], "picture": "yes" if fields["image"] else ""}
        notes.append(("upgrade.template", "template", number, names[pk],
                      {name: [None, value] for name, value in words.items() if value not in ("", None)},
                      f"This was model {pk}. Nothing of it was ever added."))
    gone = {pk: fields["name"] for pk, fields in empty.items()}
    return [*(row for row in rows if not (row["model"] == "inventory.product" and row["pk"] in gone)), *made], notes, gone


def _names(products, taken):
    """A name for each template, once in its category. Models with the same name get a detail that tells them apart."""
    alike = Counter((p["category"], p["name"].casefold()) for p in products.values())
    values = Counter((p["category"], p["name"].casefold(), field, p[field].casefold())
                     for p in products.values() for field in DETAILS[1:5])
    names = {}
    for pk, product in products.items():
        category, name = product["category"], product["name"]
        if alike[category, name.casefold()] > 1:
            own = [product[field] for field in DETAILS[1:5] if product[field].strip()
                   and values[category, name.casefold(), field, product[field].casefold()] == 1]
            name = _fit(name, f" ({own[0]})") if own else name
        start, n = name, 2
        while (category, name.casefold()) in taken:
            name, n = _fit(start, f" {n}"), n + 1
        taken.add((category, name.casefold()))
        names[pk] = name
    return names


def _fit(name, end):
    return name[:160 - len(end)].rstrip() + end


def mend_filter(query, gone):
    """A saved filter for a model that is gone looks for its name, so it finds the model once that is there again."""
    parts = dict(parse_qsl(query))
    if not parts.get("model", "").isdigit() or int(parts["model"]) not in gone:
        return query
    text = " ".join(filter(None, [parts.pop("q", ""), gone[int(parts.pop("model"))]]))
    return urlencode({"q": text, **parts})
