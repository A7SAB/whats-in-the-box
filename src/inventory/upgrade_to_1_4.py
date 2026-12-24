"""Turning a 1.2 or 1.3 inventory into models and pieces.

Used by migration 0010 and when an older inventory backup is restored, so both
give the same result. It works on plain rows, as Django's serializers write them:
{"model": "inventory.item", "pk": 12, "fields": {...}}. It never looks at the
current models. Don't change it when those change; add a next step instead.

Items keep their number, and with it their stock, loans, files, history and
printed labels. Nothing is added up and nothing is thrown away.
"""
from collections import Counter, defaultdict

HIDDEN, OPTIONAL, REQUIRED = "hidden", "optional", "required"
SHARED_RULES = ["description", "manufacturer", "model_number", "part_number"]
# What the built-in “Device” type insisted on. People typed nonsense to get past it.
RELAXED = {"manufacturer", "model_number", "serial_number"}
OLD_ONLY = {"inventory.itemtype", "inventory.typefield"}


def is_old(rows):
    """Whether these rows come from before 1.4."""
    return any(row["model"] in OLD_ONLY or (row["model"] == "inventory.item" and "group" in row["fields"]) or
               (row["model"] == "inventory.group" and "category" in row["fields"]) for row in rows)


def _text(value):
    return (value or "").strip()


class _Type:
    def __init__(self, row, fields):
        self.pk, self.values, self.fields = row["pk"], row["fields"], fields
        self.name = self.values["name"]
        self.is_device = self.name == "Device"

    @property
    def single(self):
        return bool(self.values.get("one_of_a_kind"))

    def need(self, rule):
        need = self.values.get(f"need_{rule}", OPTIONAL)
        if rule == "serial_number" and self.single:
            need = REQUIRED
        return OPTIONAL if need == REQUIRED and self.is_device and rule in RELAXED else need


def upgrade(rows, unasked=frozenset()):
    """Returns (new rows, notes for the audit log).

    `unasked` holds the categories where serial numbers are required only because an
    earlier upgrade turned that on, not because somebody chose it.
    A note is (action, table, number, name, changes, text).
    """
    old = defaultdict(dict)
    for row in rows:
        old[row["model"].removeprefix("inventory.")][row["pk"]] = row["fields"]
    type_fields = defaultdict(list)
    for pk, fields in sorted(old["typefield"].items(), key=lambda f: (f[1]["order"], f[0])):
        type_fields[fields["type"]].append((pk, fields))
    types = {pk: _Type({"pk": pk, "fields": fields}, type_fields[pk]) for pk, fields in sorted(old["itemtype"].items())}
    held = Counter()
    for stock in old["stock"].values():
        held[stock["item"]] += stock["quantity"]
    for loan in old["loan"].values():
        if not loan["returned_at"]:
            held[loan["item"]] += loan["quantity"]
    members = defaultdict(list)
    for pk, item in sorted(old["item"].items()):
        members[old["group"][item["group"]]["category"]].append(pk)

    notes = []
    groups = _groups(old)
    categories, details, moved = _categories(old, types, members, held, unasked, notes)
    products, items = _products(old, types, members, held, moved, set(groups), notes)

    def out(name, table):
        return [{"model": f"inventory.{name}", "pk": pk, "fields": fields} for pk, fields in sorted(table.items())]

    return [*out("category", categories), *out("categoryfield", details), *out("group", groups),
            *out("location", old["location"]), *out("product", products), *out("item", items),
            *out("stock", old["stock"]), *out("attachment", old["attachment"]), *out("loan", old["loan"])], notes


def _groups(old):
    """Groups stand on their own now. The automatic “General” ones said nothing, so they go."""
    kept = {pk: fields for pk, fields in old["group"].items() if _text(fields["name"]).lower() != "general"}
    names = Counter(_text(fields["name"]).lower() for fields in kept.values())
    result, taken = {}, {name for name, count in names.items() if count == 1}
    for pk, fields in sorted(kept.items()):
        name = _text(fields["name"])
        if names[name.lower()] > 1:
            base = name = f"{old['category'][fields['category']]['name']} – {name}"
            count = 2
            while name.lower() in taken:
                name, count = f"{base} ({count})", count + 1
            taken.add(name.lower())
        result[pk] = {"name": name, "description": "", "is_archived": fields["is_archived"]}
    return result


def _categories(old, types, members, held, unasked, notes):
    """The rules and extra details of the object types move to the categories that used them."""
    categories, details, moved, placed = {}, {}, {}, set()
    for pk, fields in sorted(old["category"].items()):
        items = [old["item"][i] for i in members[pk]]
        usual = types.get(fields.get("default_type"))
        used = [types[t] for t in sorted({item["type"] for item in items})]
        involved = list(dict.fromkeys([*([usual] if usual else []), *used]))
        placed.update(kind.pk for kind in involved)
        lost = []

        def decide(asks, usual=usual, used=used):
            """Kept where it was the rule for the whole category: its usual type, or every type in it."""
            return bool((usual and asks(usual)) or (used and all(asks(kind) for kind in used)))

        def rule(name, items=items, involved=involved, decide=decide, lost=lost):
            if decide(lambda kind: kind.need(name) == REQUIRED):
                return REQUIRED
            lost += [f"{name.replace('_', ' ')} ({kind.name})" for kind in involved if kind.need(name) == REQUIRED]
            empty = not any(_text(item[name]) for item in items)
            return HIDDEN if involved and empty and all(kind.need(name) == HIDDEN for kind in involved) else OPTIONAL

        asked = fields.get("serial_numbers")
        if asked is None:  # 1.2 had no such setting
            asked = OPTIONAL if (usual and usual.single) or any(_text(i["serial_number"]) for i in items) else HIDDEN
        if asked == REQUIRED and pk in unasked:
            asked = OPTIONAL
        by_piece = asked != HIDDEN or bool(usual and (usual.single or usual.is_device))
        if by_piece and rule("serial_number") == REQUIRED:
            asked = REQUIRED
        categories[pk] = {
            **{name: fields[name] for name in ("name", "icon", "colour", "image", "is_archived")},
            "tracking": "pieces" if by_piece else "counted",
            "serial_numbers": (OPTIONAL if asked == HIDDEN else asked) if by_piece else HIDDEN,
            **{f"need_{name}": rule(name) for name in SHARED_RULES}}

        mine = {}  # label in small letters: number of the new detail
        for kind in involved:
            for field_pk, field in kind.fields:
                label = field["label"].strip()
                key = label.lower()
                if key not in mine:
                    def insists(other, key=key):
                        return any(f["label"].strip().lower() == key and f["required"] for _, f in other.fields)

                    mine[key] = len(details) + 1
                    details[mine[key]] = {"category": pk, "label": label, "kind": field["kind"],
                                          "required": decide(insists), "order": len(mine) - 1}
                elif details[mine[key]]["kind"] != field["kind"]:
                    details[mine[key]]["kind"] = "text"  # the only kind that fits every value
                if field["required"] and not details[mine[key]]["required"]:
                    lost.append(f"{label} ({kind.name})")
                moved[pk, str(field_pk)] = str(mine[key])
        if lost:
            notes.append(("upgrade.rules", "category", pk, fields["name"], {"no longer required": [lost, "optional"]},
                          "Only one of several object types in this category asked for it"))
    for kind in types.values():
        if kind.pk not in placed and kind.fields:
            notes.append(("upgrade.rules", "itemtype", kind.pk, kind.name,
                          {"details": [[f["label"] for _, f in kind.fields], None]},
                          "No item or category used this object type"))
    return categories, details, moved


def _commonest(values):
    """The spelling that most items use; the oldest item decides a tie."""
    return Counter(values).most_common(1)[0][0]


def _products(old, types, members, held, moved, groups, notes):
    products, items = {}, {}
    for category, pks in sorted(members.items()):
        alike = defaultdict(list)
        for pk in pks:
            item = old["item"][pk]
            # The unit counts too: boxes and sheets can't share one total.
            alike[tuple(_text(item[n]).lower() for n in ("name", "manufacturer", "model_number", "part_number", "unit"))] \
                .append((pk, item))
        for same in alike.values():
            number = len(products) + 1
            first = min(same, key=lambda i: (i[1]["created_at"], i[0]))[1]
            last = max(same, key=lambda i: (i[1]["updated_at"], i[0]))[1]
            descriptions = {_text(item["description"]) for _, item in same}
            warnings = sorted({item["low_stock_at"] for _, item in same if item["low_stock_at"] is not None})
            pieces = 0
            for pk, item in same:
                single = types[item["type"]].single or old["category"][category].get("serial_numbers") == REQUIRED
                piece = held[pk] <= 1 and bool(_text(item["serial_number"]) or single)
                pieces += piece
                extra = {moved[category, key]: value for key, value in (item["extra"] or {}).items()
                         if (category, key) in moved}
                items[pk] = {
                    "product": number, "number": pieces if piece else None,
                    "description": "" if len(descriptions) == 1 else item["description"],
                    "groups": [item["group"]] if item["group"] in groups else [], "extra": extra,
                    **{name: item[name] for name in ("serial_number", "notes", "extra_text", "is_archived", "created_at",
                                                     "updated_at", "created_by", "updated_by", "version")}}
            products[number] = {
                "category": category,
                **{name: _commonest(_text(item[name]) for _, item in same)
                   for name in ("name", "manufacturer", "model_number", "part_number", "unit")},
                "description": first["description"] if len(descriptions) == 1 else "",
                "image": "", "usual_location": None, "low_stock_at": warnings[-1] if warnings else None,
                "next_number": pieces + 1, "version": 1,
                "created_at": first["created_at"], "created_by": first["created_by"],
                "updated_at": last["updated_at"], "updated_by": last["updated_by"]}
            if len(same) > 1:
                changes = {"records": [None, [f"{pk}: {item['name']}" for pk, item in same]]}
                if len(warnings) > 1:
                    changes["low stock at"] = [warnings, warnings[-1]]
                notes.append(("upgrade.combined", "product", number, products[number]["name"], changes,
                              f"{len(same)} records with the same details"))
    return products, items
