"""Everything that changes the inventory.

The browser, the CLI and the CSV import all go through these functions, so
permissions, validation and the audit log work the same everywhere.
"""
import uuid

from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, transaction
from django.db.models import ProtectedError, Sum
from django.utils import timezone

from audit.log import diff, record, snapshot
from core.models import SiteSettings

from .models import Attachment, Category, CategoryField, Group, Item, Loan, Location, Need, Product, SavedFilter, Stock
from .uploads import clean_picture, clean_upload

# What all pieces of a model share, and what each piece or counted amount has for itself.
PRODUCT_FIELDS = ["category", "name", "manufacturer", "model_number", "part_number", "unit", "description",
                  "usual_location", "low_stock_at"]
ITEM_FIELDS = ["serial_number", "batch", "expires", "description", "notes"]
MAX_QUANTITY = 1_000_000_000
MAX_PIECES = 200  # added or split off at one time
MAX_ATTACHMENTS = 12


def _clean(value):
    return value.strip() if isinstance(value, str) else value


def _quantity(value):
    if not isinstance(value, int) or isinstance(value, bool) or value < 0 or value > MAX_QUANTITY:
        raise ValidationError("Quantity must be a whole number, zero or more.")
    return value


def _lock(item):
    return Item.objects.select_for_update(of=("self",)).with_product().get(pk=item.pk)


def _lock_product(product):
    return Product.objects.select_for_update(of=("self",)).select_related("category").get(pk=product.pk)


def _touch(actor, record_):
    """For an item or a model that changed.

    Without an actor nobody is named, for example when a thing was taken: the item page is
    open to everybody, and who took it isn't. The audit log knows.
    """
    record_.updated_by = actor.user if actor else None
    record_.version += 1
    record_.save()


def _stock_of(item):
    """{location: quantity}, keyed by the location itself so equal labels can't be confused."""
    return {s.location: s.quantity for s in item.stock.select_related("location")}


def _stock_changes(before, after):
    return {str(place): change for place, change in diff(before, after).items()}


# --- What the category asks for ----------------------------------------------

def _clean_extra(product, given):
    """Check the details that a piece of this model can have, and drop the others.

    Those that belong to an attribute that is switched off stay as they are.
    """
    from .setups import clean_value
    off = {a.key for a in product.attributes.all() if a.is_off}
    values, errors = {key: given[key] for key in off if given.get(key)}, {}
    for field in product.piece_fields():
        try:
            value = clean_value(field, given.get(field.key, ""))
        except ValidationError as exc:
            errors[f"x_{field.key}"] = exc.messages[0]
            value = str(given[field.key]).strip()
        if value:
            values[field.key] = value
    return values, errors


def _missing(category, names, now, before=None):
    """Errors for details that must be filled in.

    `before` holds the old values when something is changed. What was already empty may
    stay empty: a rule made later must not stop people from correcting something else.
    """
    errors = {}
    for name in names:
        if category.rules[name] == Need.REQUIRED and not now[name] and (before is None or before[name]):
            label = "Brand" if name == "manufacturer" else name.replace("_", " ").capitalize()
            errors[name] = f"{label} is required in “{category}”."
    return errors


def _serial_number_lock():
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(724502)")


def _check_details(item, extra_before=None, serial_before=None, moved=False):
    """Everything about one item that its category decides."""
    category, fresh = item.category, item.pk is None or moved
    item.extra, errors = _clean_extra(item.product, item.extra or {})
    item.extra_text = _extra_text(item)
    for field in item.product.piece_fields():
        if field.required and not item.extra.get(field.key) and (fresh or (extra_before or {}).get(field.key)):
            errors.setdefault(f"x_{field.key}", f"{field.label} is required in “{category}”.")
    errors.update(_missing(category, ["serial_number"], {"serial_number": item.serial_number},
                           None if fresh else {"serial_number": serial_before}))
    if item.is_piece and item.serial_number and item.serial_number.lower() != (serial_before or "").lower():
        # The lock makes two people adding the same serial number at once take turns.
        _serial_number_lock()
        twin = Item.objects.pieces().with_product().filter(serial_number__iexact=item.serial_number) \
            .exclude(pk=item.pk).first()
        if twin:
            errors["serial_number"] = f"Serial number {item.serial_number} is already recorded for “{twin}”."
    if errors:
        raise ValidationError(errors)


def _extra_text(item):
    """What the search looks in, next to the shared details."""
    parts = [*(value for _, value in item.extra_details()), item.batch, item.variant.name if item.variant else ""]
    return " ".join(filter(None, parts))


def _held(item):
    """In stock and on loan together."""
    return sum(item.stock.values_list("quantity", flat=True)) + \
        sum(item.loans.open().values_list("quantity", flat=True))


def _check_single(item):
    """A piece exists once: in one place, or with one person."""
    if item.product.by_label and not item.is_piece:
        if item.stock.filter(quantity__gt=1).exists():
            raise ValidationError(f"“{item}” is followed by a label, not by a number.")
        _settle_label(item)
    if item.is_piece and _held(item) > 1:
        raise ValidationError(f"“{item}” is one piece, so there can only be 1. Add the others as pieces of their own.")


def _settle_label(item):
    """Something that is only followed by a label: the label and the place must tell the same story."""
    here = item.stock.filter(quantity__gt=0).exists()
    meaning = (item.condition_label or {}).get("meaning")
    if here == (meaning in ("fine", "low")) or item.is_personal and not here:
        return  # somebody's own thing without a place is with them
    item.condition = item.product.first_condition("fine" if here else "none")
    Item.objects.filter(pk=item.pk).update(condition=item.condition)


def _extra_labels(item):
    return {f.label: value for f, value in item.extra_details()}


def _check_can_be_single(items, which):
    """Before insisting on serial numbers, make sure that the existing items could answer."""
    _serial_number_lock()
    lent = dict(Loan.objects.open().filter(item__in=items).order_by().values_list("item").annotate(Sum("quantity")))
    rows = list(items.with_totals())
    if any(item.total + lent.get(item.pk, 0) > 1 for item in rows):
        raise ValidationError(f"Some items {which} have more than 1 piece in one record, so they can't each have a "
                              "serial number. Split them into pieces first.")
    serials = [item.serial_number.lower() for item in rows]
    others = Item.objects.pieces().exclude(pk__in=[item.pk for item in rows])
    if "" in serials or len(serials) != len(set(serials)) or set(serials) & {
            n.lower() for n in others.values_list("serial_number", flat=True)}:
        raise ValidationError(f"Some items {which} have no serial number, or share one. Correct them first.")


# --- Models -----------------------------------------------------------------

def _clean_product(product, before=None):
    product.unit = product.unit or "pcs"
    product.full_clean()
    errors = _missing(product.category, ["description", "manufacturer", "model_number", "part_number"],
                      {name: getattr(product, name) for name in PRODUCT_FIELDS}, before)
    if errors:
        raise ValidationError(errors)


def _check_category(category):
    if category.is_archived:
        raise ValidationError({"category": f"The category “{category}” is archived. Choose another one."})


@transaction.atomic
def create_product(actor, *, image=None, **values):
    actor.require("items.add")
    return _create_product(actor, image, values)


def _create_product(actor, image, values):
    unknown = set(values) - set(PRODUCT_FIELDS)
    if unknown:
        raise ValueError(unknown)
    product = Product(created_by=actor.user, updated_by=actor.user, **{k: _clean(v) for k, v in values.items()})
    _clean_product(product)
    _check_category(product.category)
    if image:
        product.image.save("picture", _product_picture(image), save=False)
    product.save()
    changes = {k: v for k, v in diff({}, snapshot(product, PRODUCT_FIELDS)).items() if v[1] not in ("", None)}
    record(actor, "product.created", product, changes)
    return product


def _product_picture(upload):
    content, content_type = clean_upload(upload)
    if not content_type.startswith("image/"):
        raise ValidationError("Use a JPEG, PNG or WebP image.")
    return content


def find_product(category, name, **values):
    """The model with exactly these details, ignoring capitals. `values` may leave some out."""
    wanted = {f"{field}__iexact": _clean(values[field]) for field in Product.IDENTITY if field in values}
    return Product.objects.filter(category=category, name__iexact=_clean(name), **wanted).order_by("pk").first()


@transaction.atomic
def update_product(actor, product, *, expected_version=None, image=None, remove_image=False, **values):
    """Change what all pieces of a model share."""
    actor.require("items.edit")
    return _update_product(actor, product, expected_version, image, remove_image, values)


def _update_product(actor, product, expected_version, image, remove_image, values):
    product = _lock_product(product)
    if expected_version is not None and product.version != expected_version:
        raise ValidationError("Someone else changed this item while you were editing it. "
                              "Open it again to see their changes, then redo yours.", code="conflict")
    before, category = snapshot(product, PRODUCT_FIELDS), product.category
    for name, value in values.items():
        if name not in PRODUCT_FIELDS:
            raise ValueError(name)
        setattr(product, name, _clean(value))
    product.unit = product.unit or "pcs"
    if "alert" in product.locks and product.low_stock_at != before["low_stock_at"] and not actor.can("templates.manage"):
        raise ValidationError({"low_stock_at": "The low alert is locked by the template."})
    changes = diff(before, snapshot(product, PRODUCT_FIELDS))
    if changes:
        _clean_product(product, None if product.category != category else before)
        if product.category != category:
            _check_category(product.category)
            _change_category(product, category)
    if changes or image or remove_image:
        _check_model_owner(actor, product)
    if image or (remove_image and product.image):
        changes["picture"] = ["yes" if product.image else "no", "yes" if image else "no"]
        if product.image:
            delete_files_after_commit([(product.image.storage, product.image.name)])
        if image:
            product.image.save("picture", _product_picture(image), save=False)
        else:
            product.image = ""
    if changes:
        _touch(actor, product)
        record(actor, "product.updated", product, changes)
    return product


def _change_category(product, old):
    """The model moves to another category, with everything in it."""
    items = product.items.all()
    if product.serial_rule == Need.REQUIRED:
        _check_can_be_single(items, "of this")
    for item in items:
        item.product = product
        _carry_details(item, old.fields.all())
        if product.serial_rule == Need.REQUIRED and not item.is_piece:
            _give_number(item)
        item.save()
    product.save()


def _carry_details(item, old):
    """Details keep their value where the new model has one of the same name; the rest goes to the notes.

    `old` is the list of what the item could have before.
    """
    fields = item.product.piece_fields()
    new = {field.label.lower(): field.key for field in fields}
    extra = {key: item.extra[key] for key in new.values() if item.extra.get(key)}  # just filled in for the new one
    leftover = []
    for field in old:
        if field.key in new.values():
            continue
        if value := item.extra.get(field.key):
            if field.label.lower() in new:
                extra.setdefault(new[field.label.lower()], value)
            else:
                leftover.append(f"{field.label}: {value}")
    kept, errors = _clean_extra(item.product, extra)
    for field in fields:
        if f"x_{field.key}" in errors:  # a text that isn't the date or number the new category wants
            leftover.append(f"{field.label}: {kept.pop(field.key)}")
    item.extra = kept
    item.extra_text = _extra_text(item)
    if leftover:
        item.notes = "\n".join(filter(None, [item.notes, *leftover]))
        item.full_clean(exclude=["product"])


@transaction.atomic
def delete_product(actor, product):
    """A model with everything in it."""
    actor.require("items.delete")
    product = _lock_product(product)
    for item in list(product.items.all()):
        _delete_item(actor, item)
    _delete_product(actor, product)


def _delete_product(actor, product):
    record(actor, "product.deleted", product, {
        k: [v, None] for k, v in snapshot(product, PRODUCT_FIELDS).items() if v not in ("", None)})
    if product.image:
        delete_files_after_commit([(product.image.storage, product.image.name)])
    product.delete()


@transaction.atomic
def set_product_archived(actor, product, archived):
    """Archive or restore every piece of a model."""
    actor.require("items.delete")
    product = _lock_product(product)
    items = list(product.items.filter(is_archived=not archived))
    if archived and not product.items.exists():
        raise ValidationError(f"“{product}” has nothing to archive. Delete it instead.")
    for item in items:
        _set_archived(actor, item, archived)
    return product


# --- Items: pieces and counted amounts ----------------------------------------

def _give_number(item, number=None):
    """Make this a piece. Its number is new, or the given one when it comes from a file."""
    product = Product.objects.select_for_update().get(pk=item.product_id)
    if number and product.items.filter(number=number).exists():
        raise ValidationError(f"“{product}” already has a piece #{number}.")
    item.number = number or product.next_number
    if item.number > 2_000_000_000:
        raise ValidationError("This piece number is too high.")
    product.next_number = max(product.next_number, item.number + 1)
    product.save(update_fields=["next_number"])
    item.product.next_number = product.next_number  # so that saving the model in hand doesn't put it back


@transaction.atomic
def create_item(actor, *, stock=(), piece=None, number=None, **values):
    """Add exactly one record: a piece, or a counted amount.

    `stock` is a list of (location, quantity). Give a `product`, or a category, a name and
    other shared details; then a model with those details is found or created.
    `piece` says which of the two it is; left out, the category and the quantity decide.
    """
    actor.require("items.add")
    return _create_item(actor, stock, values, piece, number)


def product_for(actor, values):
    """Take the shared details out of `values`, and find or create their model.

    A description that differs from the one the model has stays behind, as `about`.
    """
    shared = {name: values.pop(name) for name in PRODUCT_FIELDS if name in values}
    identity = {"manufacturer": "", "model_number": "", "part_number": "", "unit": "pcs", **shared}
    identity["unit"] = identity["unit"] or "pcs"
    if not shared.get("category"):
        raise ValidationError({"category": "Choose a category."})
    found = find_product(shared["category"], shared.get("name") or "",
                         **{name: identity[name] for name in Product.IDENTITY if name != "name"})
    if found is None:
        return _create_product(actor, None, shared)
    if (_clean(shared.get("description")) or found.description) != found.description:
        values["about"] = shared["description"]  # this one differs, so it says so itself
    others = {name: shared[name] for name in ("usual_location", "low_stock_at") if shared.get(name) is not None}
    return update_product(actor, found, **others) if others and actor.can("items.edit") else found


def _create_item(actor, stock, values, piece=None, number=None):
    own = {"groups": values.pop("groups", ()), "extra": values.pop("extra", {})}
    if values.get("product") is None:
        values.pop("product", None)
        product = product_for(actor, values)
        values = {**values, "product": product, "description": values.pop("about", "")}
    category = values["product"].category
    _check_category(category)
    if values.get("owner"):
        values["owner_name"] = values["owner"].display_name
    item = Item(created_by=actor.user, updated_by=actor.user, extra=own["extra"],
                **{k: _clean(v) for k, v in values.items()})
    amount = sum(quantity for _, quantity in stock if isinstance(quantity, int))
    if piece is None:
        product = values["product"]
        piece = product.serial_rule == Need.REQUIRED or (
            amount <= 1 and (product.by_piece or bool(item.serial_number and not product.by_label)))
    _check_variant(item)
    if item.condition and not item.condition_label:
        raise ValidationError({"condition": "Choose one of the condition labels."})
    item.condition = item.condition or item.product.first_condition()
    if piece:
        _give_number(item, number)
    item.full_clean()
    _check_details(item)
    item.save()
    item.groups.set(_usable_groups(own["groups"]))
    _write_stock(item, stock)
    _check_single(item)
    changes = {k: v for k, v in diff({}, snapshot(item, ITEM_FIELDS)).items() if v[1] not in ("", None)}
    changes.update({label: [None, value] for label, value in _extra_labels(item).items()})
    if names := _group_names(item):
        changes["groups"] = [None, names]
    if item.is_personal:
        changes["owned by"] = [None, item.owner_name]
    where = {"stock": [None, _describe(_stock_of(item))]} if stock or not item.is_personal else {}
    record(actor, "item.created", item, {**changes, **where}, note="" if where else "With its owner")
    return item


def _check_variant(item):
    if item.variant and item.variant.product_id != item.product_id:
        raise ValidationError({"variant": "This belongs to another item."})


@transaction.atomic
def add_items(actor, product, *, stock=(), serials=(), with_owner=False, **values):
    """Add several of one model at once. Returns the records that were added or topped up.

    Pieces become one record each, with the serial numbers handed out in order for as far
    as they go. A counted model gets one amount, on top of what it already has.
    `with_owner` is for somebody's own thing that they keep themselves, so it has no place.
    """
    actor.require("items.add")
    product = _lock_product(product)
    serials = [s.strip() for s in serials if s.strip()]
    stock = [(place, _quantity(quantity)) for place, quantity in stock]
    amount = sum(quantity for _, quantity in stock)
    if values.get("variant") is None and any(own.required for own in product.own_attributes("version")):
        raise ValidationError({"variant": f"Say which “{product}” this is: "
                                          f"{', '.join(o.label for o in product.own_attributes('version') if o.required)}."})
    if with_owner and not (values.get("owner") or values.get("owner_name")):
        raise ValidationError("Say where it is.")
    if not product.by_piece:
        if serials:
            raise ValidationError({"serials": f"“{product.category}” is only counted, so it has no serial numbers."})
        if with_owner:
            return [_create_item(actor, [], {**values, "product": product}, piece=False)]
        return [_top_up(actor, product, stock, values)] if stock else []
    if with_owner:
        stock, amount = [(None, max(1, len(serials)))], max(1, len(serials))
    if len(serials) > amount:
        raise ValidationError({"serials": f"You entered {len(serials)} serial numbers for {amount} "
                                          f"piece{'' if amount == 1 else 's'}."})
    if amount > MAX_PIECES:
        raise ValidationError(f"You can add up to {MAX_PIECES} pieces at a time.")
    if product.serial_rule == Need.REQUIRED and len(serials) < amount:
        raise ValidationError({"serials": f"Serial number is required in “{product.category}”. Enter one for each "
                                          "piece, each on its own line."})
    if len({s.lower() for s in serials}) != len(serials):
        raise ValidationError({"serials": "The same serial number is in the list twice."})
    made, waiting = [], iter(serials)
    for place, quantity in stock:
        for _ in range(quantity):
            try:
                made.append(_create_item(actor, [(place, 1)] if place else [], {
                    **values, "product": product, "serial_number": next(waiting, "")}, piece=True))
            except ValidationError as exc:
                if "serial_number" in getattr(exc, "error_dict", {}):
                    raise ValidationError({"serials": exc.message_dict["serial_number"]}) from exc
                raise
    return made


def _top_up(actor, product, stock, values):
    """Counted things go onto the amount that is there, unless the new ones are described differently."""
    groups = set(values.get("groups", ()))
    special = values.get("notes") or values.get("description") or any((values.get("extra") or {}).values())
    owner = values.get("owner")
    if product.by_label:
        return _show_up(actor, product, stock, values)
    condition = values.get("condition") or product.first_condition()
    if not special and actor.can("stock.update") and (owner == actor.user if owner else not values.get("owner_name")):
        for item in product.items.active().filter(number=None, serial_number="", notes="", description="", extra={},
                                                  variant=values.get("variant"), condition=condition,
                                                  batch=values.get("batch") or "", expires=values.get("expires"),
                                                  owner=owner, **({} if owner else {"owner_name": ""})):
            if set(item.groups.all()) == groups:
                for place, quantity in stock:
                    if quantity:
                        _adjust(actor, item, place, quantity, "", "item.quantity")
                return item
    return _create_item(actor, stock, {**values, "product": product}, piece=False)


def _show_up(actor, product, stock, values):
    """Something with only a label: it is in these places, and nobody counts how many."""
    places = [(place, 1 if quantity else 0) for place, quantity in stock]
    item = product.items.active().filter(number=None, variant=values.get("variant"), owner_name="").first()
    if item is None or values.get("owner_name") or values.get("owner"):
        return _create_item(actor, places, {**values, "product": product}, piece=False)
    actor.require("stock.update")
    item = _lock(item)
    before = _stock_of(item)
    _write_stock(item, places)
    if values.get("condition"):
        _choose_condition(item, values["condition"])
    _check_single(item)
    _touch(actor, item)
    record(actor, "item.quantity", item, _stock_changes(before, _stock_of(item)))
    return item


def _choose_condition(item, key):
    if not item.product.condition(key):
        raise ValidationError({"condition": "Choose one of the condition labels."})
    item.condition = key
    Item.objects.filter(pk=item.pk).update(condition=key)


@transaction.atomic
def set_condition(actor, item, key, quantity=None, location=None):
    """Say how something is now, such as “Used”. Returns the record that has this label.

    For a counted amount, `quantity` of those at `location` get the label. They move to the
    record with the same version and batch that has it, which is made when it doesn't exist.
    """
    actor.require("boxes.use", "stock.update")
    item = _lock(item)
    if item.is_archived:
        raise ValidationError("This item is archived. Restore it first.")
    _check_owner(actor, item)
    old, new = item.condition_label, item.product.condition(key)
    if new is None:
        raise ValidationError("Choose one of the condition labels.")
    if new == old:
        return item
    names = [old["name"] if old else None, new["name"]]
    if item.product.by_label:
        before = _stock_of(item)
        if new["meaning"] == "none":
            item.stock.update(quantity=0)
        elif not any(before.values()):
            place = location or next(iter(before), None)
            if place is None:
                raise ValidationError("Say where it is.")
            _write_stock(item, [(place, 1)])
        _choose_condition(item, key)
        _touch(None, item)
        record(actor, "item.condition", item, {"condition": names, **_stock_changes(before, _stock_of(item))})
        return item
    if item.is_piece or quantity is None:
        _choose_condition(item, key)
        _touch(None, item)
        record(actor, "item.condition", item, {"condition": names})
        return item
    if new["meaning"] == "none":
        raise ValidationError("This label means that there is nothing left. Take them out instead.")
    if _quantity(quantity) == 0:
        raise ValidationError("Enter how many.")
    before = _stock_of(item)
    if location is None:
        filled = [place for place, amount in before.items() if amount]
        if len(filled) != 1:
            raise ValidationError("Choose the place.")
        location = filled[0]
    here = before.get(location, 0)
    if quantity > here:
        raise ValidationError(f"There are only {here} at {location}, so you can't change {quantity}.")
    twin = Item.objects.select_for_update(of=("self",)).filter(
        product=item.product, number=None, variant=item.variant, condition=key, batch=item.batch, expires=item.expires,
        owner=item.owner, owner_name=item.owner_name, extra=item.extra, is_archived=False).exclude(pk=item.pk).first()
    if twin is None and quantity == _held(item):  # all of them, so the record and its printed label stay the same
        _choose_condition(item, key)
        _touch(None, item)
        record(actor, "item.condition", item, {"condition": names})
        return item
    if twin is None:
        twin = Item(product=item.product, variant=item.variant, condition=key, batch=item.batch, expires=item.expires,
                    extra=item.extra, extra_text=item.extra_text, owner=item.owner, owner_name=item.owner_name,
                    created_by=actor.user, updated_by=actor.user)
        twin.save()
        twin.groups.set(item.groups.all())
    twin = _lock(twin)
    there = _stock_of(twin).get(location, 0)
    _write_stock(item, [(location, here - quantity)])
    _write_stock(twin, [(location, there + quantity)])
    for one in (item, twin):
        _touch(None, one)
    record(actor, "item.condition", item, {"condition": names, str(location): [here, here - quantity]},
           note=f"{quantity} of them")
    record(actor, "item.condition", twin, {str(location): [there, there + quantity]}, note=f"{quantity} that were {names[0]}")
    return twin


@transaction.atomic
def set_variant(actor, item, variant):
    """Say which version a record is, for example for what was there before the model had versions."""
    actor.require("items.edit")
    item = _lock(item)
    _check_owner(actor, item)
    before, item.variant = item.variant, variant
    if before == variant:
        return item
    _check_variant(item)
    item.extra_text = _extra_text(item)
    _touch(actor, item)
    record(actor, "item.updated", item, {"version": [str(before) if before else None, str(variant) if variant else None]})
    return item


@transaction.atomic
def update_item(actor, item, *, stock=None, expected_version=None, extra=None, groups=None, product=None, **values):
    """Change details, and optionally replace the whole set of locations and quantities.

    `product` moves the item to another model. Shared details, such as the name or the
    brand, are changed in the model and so for every piece of it. The one name that both
    have is `description`; here it is the item's own.
    """
    shared = {name: values.pop(name) for name in PRODUCT_FIELDS if name in values and name != "description"}
    item = _lock(item)
    if expected_version is not None and item.version != expected_version:
        raise ValidationError("Someone else changed this item while you were editing it. "
                              "Open it again to see their changes, then redo yours.", code="conflict")
    if shared:
        actor.require("items.edit")
        item.product = _update_product(actor, item.product, None, None, False, shared)
        item = _lock(item)
    before, stock_before = snapshot(item, ITEM_FIELDS), _stock_of(item)
    extra_before, labels_before, groups_before = dict(item.extra), _extra_labels(item), _group_names(item)
    old = item.product
    for name, value in values.items():
        if name not in ITEM_FIELDS:
            raise ValueError(name)
        setattr(item, name, _clean(value))
    if extra is not None:
        item.extra = {**item.extra, **extra}
    moved = product is not None and product.pk != old.pk
    if moved:
        _move_to(item, _lock_product(product), stock)
    changes = diff(before, snapshot(item, ITEM_FIELDS))
    if moved:
        changes["model"] = [str(old), str(item.product)]
    if changes or extra is not None:
        item.full_clean()
        _check_details(item, extra_before, before["serial_number"], moved and item.category != old.category)
        changes.update(diff(labels_before, _extra_labels(item)))
    if groups is not None:
        item.groups.set(_usable_groups(groups, item))
        if _group_names(item) != groups_before:
            changes["groups"] = [groups_before, _group_names(item)]
    if changes:
        actor.require("items.edit")
    stock_after = stock_before
    if stock is not None:
        _write_stock(item, stock, replace=True)
        stock_after = _stock_of(item)
        if stock_after != stock_before:
            actor.require("stock.update")
    if stock is not None or moved:
        _check_single(item)
    if changes or stock_after != stock_before:
        _check_owner(actor, item)
        _touch(actor, item)
    if changes:
        record(actor, "item.updated", item, changes)
    if stock_after != stock_before:
        record(actor, "item.quantity", item, _stock_changes(stock_before, stock_after))
    if moved and not old.items.exists():
        _delete_product(actor, old)  # nothing is left of it, for example after sorting a scanned-in thing
    return item


def _move_to(item, product, stock):
    old, condition, variant = item.product.piece_fields(), item.condition_label, item.variant
    _check_category(product.category)
    item.product = product
    item.condition = next((c["id"] for c in product.conditions if condition and c["name"].lower() == condition["name"].lower()),
                          product.first_condition())
    item.variant = product.variants.filter(name__iexact=variant.name).first() if variant else None
    _carry_details(item, old)
    held = sum(q for _, q in stock) + sum(item.loans.open().values_list("quantity", flat=True)) \
        if stock is not None else _held(item)
    if item.is_piece or product.serial_rule == Need.REQUIRED or (product.by_piece and held <= 1):
        item.number = None
        _give_number(item)


def _usable_groups(groups, item=None):
    """An archived group takes nothing new, but keeps what it has."""
    groups = list(groups)
    held = set(item.groups.all()) if item else set()
    for group in groups:
        if group.is_archived and group not in held:
            raise ValidationError({"groups": f"The group “{group}” is archived. Choose another one."})
    return groups


def _group_names(item):
    return [str(group) for group in item.groups.all()]


@transaction.atomic
def change_groups(actor, items, *, add=(), remove=()):
    """Put many items in groups, or take them out, in one go. Returns how many changed."""
    actor.require("items.edit")
    changed = 0
    for item in Item.objects.filter(pk__in=[i.pk for i in items]).order_by("pk"):
        item = _lock(item)
        before = _group_names(item)
        item.groups.set(_usable_groups((set(item.groups.all()) - set(remove)) | set(add), item))
        after = _group_names(item)
        if after != before:
            _check_owner(actor, item)
            _touch(actor, item)
            record(actor, "item.updated", item, {"groups": [before, after]})
            changed += 1
    return changed


@transaction.atomic
def set_serial_numbers(actor, product, serials):
    """Fill in serial numbers later. `serials` is {item id: serial number}; empty ones are skipped."""
    actor.require("items.edit")
    changed = 0
    for item in product.items.filter(pk__in=serials).order_by("pk"):
        serial = serials[item.pk].strip()
        if serial and serial != item.serial_number:
            try:
                update_item(actor, item, serial_number=serial)
            except ValidationError as exc:
                raise ValidationError(f"{item}: {' '.join(exc.messages)}") from exc
            changed += 1
    return changed


@transaction.atomic
def split_item(actor, item):
    """Turn a counted amount into pieces, each where it is now. Returns the pieces.

    Without loans this record becomes the first piece, so its history and its printed label go
    on. With loans it stays, for as long as something is out, and only what is here is split.
    """
    for capability in ("items.edit", "stock.update"):
        actor.require(capability)
    item = _lock(item)
    if item.is_piece:
        raise ValidationError(f"“{item}” is already one piece.")
    if item.is_archived:
        raise ValidationError("This item is archived. Restore it first.")
    _check_owner(actor, item)
    before = _stock_of(item)
    places = [place for place, quantity in before.items() for _ in range(min(quantity, MAX_PIECES + 1))]
    if not places:
        raise ValidationError("None are in stock, so there is nothing to split.")
    if len(places) > MAX_PIECES:
        raise ValidationError(f"You can split up to {MAX_PIECES} at a time.")
    if item.product.by_label:
        raise ValidationError("This is only followed by a label, so nobody knows how many there are.")
    if item.product.serial_rule == Need.REQUIRED and not (len(places) == 1 and item.serial_number):
        raise ValidationError(f"“{item.category}” requires serial numbers. Make them optional before splitting.")
    lent = item.loans.open().exists()
    first = [] if lent else [places.pop(0)]
    if first:
        _give_number(item)
        item.save()
    _write_stock(item, [(place, 1) for place in first] or [(place, 0) for place in before], replace=True)
    groups, made = list(item.groups.all()), []
    for place in places:
        piece = Item(product=item.product, description=item.description, notes=item.notes, extra=item.extra,
                     extra_text=item.extra_text, owner=item.owner, variant=item.variant, condition=item.condition,
                     batch=item.batch, expires=item.expires,
                     owner_name=item.owner_name, created_by=actor.user, updated_by=actor.user)
        _give_number(piece)
        piece.save()
        piece.groups.set(groups)
        _write_stock(piece, [(place, 1)])
        record(actor, "item.created", piece, {"stock": [None, f"1 at {place}"]}, note=f"Split from record {item.pk}")
        made.append(piece)
    _touch(actor, item)
    pieces = [item, *made] if first else made
    record(actor, "item.split", item, _stock_changes(before, _stock_of(item)), note=f"Into {len(pieces)} pieces")
    return pieces


def _describe(stock):
    return "; ".join(f"{quantity} at {place}" for place, quantity in stock.items()) or "none"


def _write_stock(item, rows, replace=False):
    seen = set()
    for location, quantity in rows:
        if location.pk in seen:
            raise ValidationError(f"{location} is listed twice.")
        seen.add(location.pk)
        existing = Stock.objects.filter(item=item, location=location).first()
        if location.is_archived and existing is None:
            raise ValidationError(f"{location} is archived. Choose another location.")
        if existing is None:
            Stock.objects.create(item=item, location=location, quantity=_quantity(quantity))
        elif existing.quantity != quantity:
            existing.quantity = _quantity(quantity)
            existing.save(update_fields=["quantity"])
    if replace:
        item.stock.exclude(location__in=seen).delete()


@transaction.atomic
def adjust_stock(actor, item, location, delta, note=""):
    """Add (positive) or take (negative) some of an item at one location."""
    actor.require("stock.update")
    _check_owner(actor, item)
    return _adjust(actor, item, location, delta, note, "item.quantity")


def _adjust(actor, item, location, delta, note, action):
    if not isinstance(delta, int) or delta == 0:
        raise ValidationError("Enter how many to add or take.")
    item = _lock(item)
    if item.product.by_label and not item.is_piece:
        raise ValidationError(f"“{item}” is followed by a label, not by a number. Choose how it is now.")
    if item.is_archived:
        raise ValidationError("This item is archived. Restore it before changing its stock.")
    row = Stock.objects.filter(item=item, location=location).first()
    before = row.quantity if row else 0
    after = before + delta
    if after < 0:
        raise ValidationError(f"There are only {before} at {location}, so you can't take {-delta}.")
    _write_stock(item, [(location, _quantity(after))])
    _check_single(item)
    _touch(None if action in {"item.taken", "item.put"} else actor, item)
    record(actor, action, item, {str(location): [before, after]}, note=note)
    return after


@transaction.atomic
def move_stock(actor, item, source, target, quantity, note=""):
    return _move_stock(actor, item, source, target, quantity, note)


def _move_stock(actor, item, source, target, quantity, note="", *, archived_too=False, leave=False):
    """Returns how many were at the target before.

    `archived_too` is for emptying a place, because an archived item can't be left behind in one that goes.
    `leave` puts back a label that was at both places, without taking it from the first.
    """
    actor.require("stock.update")
    if source.pk == target.pk:
        raise ValidationError("Choose two different locations.")
    if _quantity(quantity) == 0:
        raise ValidationError("Enter how many to move.")
    item = _lock(item)
    if item.is_archived and not archived_too:
        raise ValidationError("This item is archived. Restore it before moving its stock.")
    _check_owner(actor, item)
    before = _stock_of(item)
    here, there = before.get(source, 0), before.get(target, 0)
    if quantity > here:
        raise ValidationError(f"There are only {here} at {source}, so you can't move {quantity}.")
    after = 1 if item.product.by_label and not item.is_piece else _quantity(there + quantity)
    left = here if leave else here - quantity
    _write_stock(item, [(source, left), (target, after)])
    _touch(actor, item)
    record(actor, "item.moved", item, {str(source): [here, left], str(target): [there, after]}, note=note)
    return there


@transaction.atomic
def set_item_archived(actor, item, archived):
    actor.require("items.delete")
    return _set_archived(actor, item, archived)


def _set_archived(actor, item, archived):
    item = _lock(item)
    if item.is_archived == archived:
        return item
    if not archived and item.category.is_archived:
        raise ValidationError(f"Restore the category “{item.category}” first.")
    if archived:
        _check_owner(actor, item)
        _nothing_lent(actor, item, "archiving")
    item.is_archived = archived
    _touch(actor, item)
    record(actor, "item.archived" if archived else "item.restored", item)
    return item


@transaction.atomic
def delete_item(actor, item):
    """Delete one record.

    A model outlives its last piece, so that more can be added. A counted amount is all
    there is to its model, so the model goes with the last one.
    """
    actor.require("items.delete")
    product = _lock_product(item.product)
    _delete_item(actor, item)
    if not item.is_piece and not product.items.exists():
        _delete_product(actor, product)


def _delete_item(actor, item):
    item = _lock(item)
    _check_owner(actor, item)
    _nothing_lent(actor, item, "deleting")
    record(actor, "item.deleted", item, {
        **{k: [v, None] for k, v in snapshot(item, ITEM_FIELDS).items() if v not in ("", None)},
        "stock": [_describe(_stock_of(item)), None]})
    files = [(a.file.storage, a.file.name) for a in item.attachments.all()]
    item.delete()
    delete_files_after_commit(files)


def delete_files_after_commit(files):
    for storage, name in files:
        transaction.on_commit(lambda storage=storage, name=name: storage.delete(name))


# --- What belongs to a person ------------------------------------------------

def _check_owner(actor, item):
    """A personal thing is changed by its owner, or by somebody who manages what belongs to people."""
    if not item.is_personal or (actor.user and item.owner_id == actor.user.pk):
        return
    if not actor.can("holders.manage"):
        raise ValidationError(f"“{item}” belongs to {item.owned_by}, so only they or an inventory manager can do this.")
    actor.require("holders.manage")  # also asks for the password on a remembered phone


def _check_model_owner(actor, product):
    """A model that only has personal things in it belongs to those people as well."""
    items = list(product.items.with_product())
    if items and all(item.is_personal for item in items) \
            and not (actor.user and any(item.owner_id == actor.user.pk for item in items)):
        _check_owner(actor, items[0])


@transaction.atomic
def set_owner(actor, item, owner=None, owner_name=""):
    """Make this somebody's own, or with nothing given the company's.

    People say so while they register something. After that it is up to a manager, so that
    nobody can claim what is here already.
    """
    actor.require("holders.manage")
    item = _lock(item)
    before, name = item.owned_by, owner.display_name if owner else owner_name.strip()
    if (item.owner, item.owned_by) == (owner, name):
        return item
    item.owner, item.owner_name = owner, name
    item.full_clean(exclude=["product"])
    for loan in item.loans.open():
        if item.is_owner(loan.holder, loan.person):  # whoever has it has their own thing now
            _go_home(actor, item, loan)
    _touch(actor, item)
    record(actor, "item.owner", item, {"owned by": [before or "the company", name or "the company"]})
    return item


# --- Who has what -------------------------------------------------------------

def _may_go(item):
    """Some conditions stop people from taking a thing, such as “To be repaired”."""
    if (item.condition_label or {}).get("stops"):
        raise ValidationError(f"“{item}” is marked “{item.condition_label['name']}”, so it can't be taken now.")


def _nothing_lent(actor, item, doing):
    loan = item.loans.open().select_related("holder", "item").first()
    if loan:
        who = loan.held_by if loan.shown_to(actor) else "Someone"
        raise ValidationError(f"{who} still has {loan.quantity} of this. Record the return before {doing} it.")


def _recipient(holder, person):
    if holder and not holder.is_active:
        raise ValidationError({"user": f"The account of {holder.display_name} is deactivated. Choose somebody else."})
    name = holder.display_name if holder else person.strip()
    if not name:
        raise ValidationError({"user": "Choose who it is for, or type a name."})
    return name


def _open_loan(actor, item, quantity, source, *, holder, person, reason, due, for_good):
    """The entry that says who has it from now on."""
    name, reason = _recipient(holder, person), reason.strip()
    mine = bool(holder and actor.user and holder.pk == actor.user.pk)
    if not reason and not (mine and item.owner_id == holder.pk):  # nobody explains taking their own things
        raise ValidationError({"why": "Choose what it is for."})
    if due and due < timezone.localdate():
        raise ValidationError({"due": "This date is in the past."})
    for_good = for_good and not mine
    loan = Loan(item=item, quantity=quantity, person=name, holder=holder, source=source, note=reason,
                due=None if for_good else due, for_good=for_good, lent_by=actor.user)
    loan.full_clean()
    loan.save()
    return loan


def _loan_note(loan, start):
    return start + (f": {loan.note}" if loan.note else "") + (f", back by {loan.due:%d %b %Y}" if loan.due else "") + (
        ", not coming back" if loan.for_good else "")


@transaction.atomic
def take(actor, item, location, quantity, *, holder=None, person="", reason="", due=None, for_good=False):
    """Take something for yourself, or hand it to somebody. It stays known who has it.

    `holder` is a user, `person` the name of somebody without an account. With `for_good`
    nobody expects it back, so it also leaves the lists.

    Nobody borrows their own things. When it is for its owner it only leaves its place, and the
    entry that is returned wasn't saved. Without a `location` it comes straight from its owner.
    """
    actor.require("boxes.use", "stock.update")
    if _quantity(quantity) == 0:
        raise ValidationError("Enter how many you are taking.")
    item = _lock(item)
    if item.is_archived:
        raise ValidationError("This item is archived. Restore it first.")
    if item.product.by_label and not item.is_piece:
        raise ValidationError(f"“{item}” is followed by a label, not by a number. Choose how it is now.")
    _check_owner(actor, item)
    _may_go(item)
    home = item.is_owner(holder, person)
    if location is None:
        if not item.with_owner or home:
            raise ValidationError(f"“{item}” is with its owner already." if item.with_owner
                                  else "Choose where you take it from.")
        moved = {}
    else:
        here = Stock.objects.filter(item=item, location=location).values_list("quantity", flat=True).first() or 0
        if quantity > here:
            raise ValidationError(f"There are only {here} of “{item}” at {location}, so you can't take {quantity}.")
        _write_stock(item, [(location, here - quantity)])
        moved = {str(location): [here, here - quantity]}
    if home:
        _touch(None, item)
        record(actor, "item.taken", item, moved, note=f"{quantity} to its owner, {item.owned_by}")
        return Loan(item=item, quantity=quantity, person=item.owned_by, holder=item.owner, source=location, lent_by=actor.user)
    loan = _open_loan(actor, item, quantity, location, holder=holder, person=person, reason=reason, due=due,
                      for_good=for_good)
    _touch(None, item)
    mine = bool(holder and actor.user and holder.pk == actor.user.pk)
    record(actor, "item.taken" if mine else "item.given", item, moved,
           note=_loan_note(loan, f"{quantity} for own use" if mine else f"{quantity} to {loan.person}"))
    return loan


@transaction.atomic
def take_many(actor, location, picks, **details):
    """Several things from one place, for one person and one reason. `picks` is [(item, quantity)]."""
    if not picks:
        raise ValidationError("Tick what you are taking first.")
    return [take(actor, item, location, quantity, **details) for item, quantity in sorted(picks, key=lambda p: p[0].pk)]


def _lock_loan(loan):
    """The item first, as everywhere, so that two people can't wait for each other."""
    item = _lock(loan.item)
    loan = Loan.objects.select_for_update(of=("self",)).with_people().get(pk=loan.pk)
    if loan.returned_at:
        raise ValidationError("This is already back, or with somebody else.")
    return item, loan


def _end(actor, loan, how, quantity=None):
    """Finish an entry, or only a part of it. The rest then stays open."""
    quantity = loan.quantity if quantity is None else _quantity(quantity)
    if not 0 < quantity <= loan.quantity:
        raise ValidationError(f"Enter a number from 1 to {loan.quantity}.")
    ending = {"returned_at": timezone.now(), "returned_by": actor.user, "ended": how}
    if quantity < loan.quantity:
        Loan.objects.filter(pk=loan.pk).update(quantity=loan.quantity - quantity)
        since = loan.lent_at
        loan.pk, loan._state.adding, loan.quantity = None, True, quantity
        loan.save()
        ending["lent_at"] = since  # saving something new sets it to now
    Loan.objects.filter(pk=loan.pk).update(**ending)
    return quantity


@transaction.atomic
def give_back(actor, loan, location=None, quantity=None):
    """Put it back where it came from, or in another place. Anybody who finds it may do this.

    What came straight from its owner goes back to them.
    """
    actor.require("boxes.use", "stock.update")
    item, loan = _lock_loan(loan)
    location = location or loan.source
    if location is None:
        _go_home(actor, item, loan, quantity)
        return loan
    if location.is_archived:
        raise ValidationError(f"{location} is archived. Choose another place.")
    quantity = _end(actor, loan, Loan.End.RETURNED, quantity)
    here = Stock.objects.filter(item=item, location=location).values_list("quantity", flat=True).first() or 0
    _write_stock(item, [(location, _quantity(here + quantity))])
    _check_single(item)
    _touch(None, item)
    record(actor, "item.returned", item, {str(location): [here, here + quantity]}, note=f"{quantity} from {loan.held_by}")
    return loan


def _go_home(actor, item, loan, quantity=None):
    """Somebody's own thing is with them again, which nobody has to follow."""
    who = loan.held_by
    quantity = _end(actor, loan, Loan.End.RETURNED, quantity)
    _touch(None, item)
    record(actor, "item.returned", item, note=f"{quantity} from {who} to its owner, {item.owned_by}")


@transaction.atomic
def back_to_owner(actor, loan):
    """Whoever borrowed something gave it back to the person whose it is."""
    actor.require("boxes.use", "stock.update")
    item, loan = _lock_loan(loan)
    if not item.is_personal:
        raise ValidationError(f"“{item}” belongs to the company. Put it back in its place.")
    _go_home(actor, item, loan)
    return loan


@transaction.atomic
def pass_on(actor, loan, *, holder=None, person="", reason="", due=None, for_good=False, quantity=None):
    """From one person to another, without going back to the shelf first."""
    actor.require("boxes.use", "stock.update")
    item, loan = _lock_loan(loan)
    if not (actor.user and actor.user.pk in (loan.holder_id, loan.lent_by_id, item.owner_id)):
        if not actor.can("holders.manage"):
            raise ValidationError("Only the person who has it or an inventory manager can give it to somebody.")
        actor.require("holders.manage")
    return _pass_on(actor, item, loan, quantity, holder=holder, person=person, reason=reason, due=due, for_good=for_good)


def _pass_on(actor, item, loan, quantity, **details):
    old, name = loan.held_by, _recipient(details["holder"], details["person"])
    if (loan.holder, old.lower(), loan.for_good) == (details["holder"], name.lower(), details["for_good"]):
        raise ValidationError(f"{name} has it already.")
    if item.is_owner(details["holder"], details["person"]):
        _go_home(actor, item, loan, quantity)
        return Loan(item=item, quantity=loan.quantity, person=name, holder=details["holder"], source=loan.source)
    _check_owner(actor, item)
    quantity = _end(actor, loan, Loan.End.PASSED, quantity)
    new = _open_loan(actor, item, quantity, loan.source, **details)
    _touch(None, item)
    record(actor, "item.passed", item, note=_loan_note(new, f"{quantity} from {old} to {new.person}"))
    return new


@transaction.atomic
def take_over(actor, item):
    """“I have it now”: a colleague handed over a piece, and whoever has it scans its label."""
    actor.require("boxes.use", "stock.update")
    loan = item.loans.in_use().first()
    if not item.is_piece or not actor.user or loan is None:
        raise ValidationError("Nobody has this at the moment. Take it from its place instead.")
    item, loan = _lock_loan(loan)
    return _pass_on(actor, item, loan, None, holder=actor.user, person="", reason="Got it from a colleague", due=None,
                    for_good=False)


@transaction.atomic
def close_entry(actor, loan):
    """Stop following something that was given out, or that is lost or broken. The audit log keeps it all.

    A piece has nowhere left to be then, so it is archived.
    """
    actor.require("holders.manage")
    item, loan = _lock_loan(loan)
    quantity = _end(actor, loan, Loan.End.CLOSED)
    _touch(actor, item)
    record(actor, "item.closed", item, note=f"{quantity} with {loan.held_by}")
    if item.is_piece and not item.is_archived:
        _set_archived(actor, item, True)
    return loan


@transaction.atomic
def place_for(actor, room, cabinet="", spot=""):
    """Find or make the place where somebody puts a thing back."""
    actor.require("boxes.use", "stock.update")
    room, cabinet, spot = Location.tidy(room.strip(), cabinet.strip(), spot.strip())
    return Location.objects.active().filter(room__iexact=room, cabinet__iexact=cabinet, spot__iexact=spot).first() \
        or _save_entry(actor, Location, room=room, cabinet=cabinet, spot=spot)


# --- Photos and files -------------------------------------------------------

@transaction.atomic
def add_attachment(actor, item, upload):
    if not actor.can("items.add"):
        actor.require("items.edit")
    _check_owner(actor, item)
    return _attach(actor, item, upload)


def _attach(actor, item, upload):
    item = _lock(item)
    if item.attachments.count() >= MAX_ATTACHMENTS:
        raise ValidationError(f"An item can have up to {MAX_ATTACHMENTS} files.")
    content, content_type = clean_upload(upload)
    attachment = Attachment(item=item, name=(upload.name or "file")[-160:], content_type=content_type,
                            size=content.size, created_by=actor.user)
    attachment.file.save("upload", content, save=False)
    try:
        with transaction.atomic():
            attachment.save()
            record(actor, "attachment.added", item, {"file": [None, attachment.name]})
    except Exception:
        attachment.file.delete(save=False)
        raise
    return attachment


@transaction.atomic
def delete_attachment(actor, attachment):
    actor.require("items.edit")
    _check_owner(actor, attachment.item)
    record(actor, "attachment.removed", attachment.item, {"file": [attachment.name, None]})
    files = [(attachment.file.storage, attachment.file.name)]
    attachment.delete()
    delete_files_after_commit(files)


# --- Boxes, drawers and other scanned places --------------------------------

def _open_place(actor, location):
    actor.require("boxes.use", "stock.update")
    location = Location.objects.select_for_update().get(pk=location.pk)
    if location.is_archived:
        raise ValidationError(f"{location} is archived, so nothing can go in or out.")
    return location


@transaction.atomic
def put_in(actor, location, item, quantity):
    location = _open_place(actor, location)
    if _quantity(quantity) == 0:
        raise ValidationError("Enter how many you are putting in.")
    if item.is_piece:
        return _bring(actor, location, item)
    if item.product.by_label:
        item = _lock(item)
        before = _stock_of(item)
        _write_stock(item, [(location, 1)])
        if (item.condition_label or {}).get("meaning") != "fine":  # there is new
            _choose_condition(item, item.product.first_condition())
        _touch(None, item)
        record(actor, "item.put", item, _stock_changes(before, _stock_of(item)))
        return 1
    for loan in item.loans.in_use().filter(holder=actor.user) if actor.user else []:
        if quantity:  # first what this person took; only the rest is new
            back = min(quantity, loan.quantity)
            give_back(actor, loan, location, back)
            quantity -= back
    return _adjust(actor, item, location, quantity, "", "item.put") if quantity else None


@transaction.atomic
def label_at(actor, location, item, key):
    """Seen in this place: how something is now that nobody counts. “None” is only about this place."""
    location = _open_place(actor, location)
    item = _lock(item)
    label = item.product.condition(key)
    if label is None or not item.product.by_label or item.is_piece:
        raise ValidationError("Choose one of the condition labels.")
    if item.is_archived:
        raise ValidationError("This item is archived. Restore it first.")
    _check_owner(actor, item)
    before, gone = _stock_of(item), label["meaning"] == "none"
    if gone and any(quantity for place, quantity in before.items() if place != location):
        if before.get(location):
            _write_stock(item, [(location, 0)])
            _touch(None, item)
            record(actor, "item.quantity", item, {str(location): [1, 0]}, note="There is still some in another place")
        return item
    if not gone and not before.get(location):
        _write_stock(item, [(location, 1)])
        _check_single(item)
        _touch(None, item)
        record(actor, "item.put", item, {str(location): [before.get(location), 1]})
    return set_condition(actor, item, key, location=location)


def _bring(actor, location, item):
    """A piece that turns up here must have left wherever it was."""
    item = _lock(item)
    if item.is_archived:
        raise ValidationError("This item is archived. Restore it before changing its stock.")
    for loan in item.loans.open().select_for_update(of=("self",)).select_related("holder"):
        _end(actor, loan, Loan.End.RETURNED)
        record(actor, "item.returned", item, note=f"{loan.quantity} from {loan.held_by}")
    before = _stock_of(item)
    _write_stock(item, [*((place, 0) for place in before if place != location), (location, 1)])
    after = _stock_of(item)
    if after != before:
        _touch(None, item)
        record(actor, "item.put", item, _stock_changes(before, after))
    return 1


@transaction.atomic
def take_out(actor, location, item, quantity):
    """Something that is used up, such as cables. Nobody is asked anything, and it is only counted down."""
    location = _open_place(actor, location)
    if _quantity(quantity) == 0:
        raise ValidationError("Enter how many you are taking.")
    if not item.is_consumable:
        raise ValidationError(f"Say who “{item}” is for.")
    _check_owner(actor, item)
    _may_go(item)
    return _adjust(actor, item, location, -quantity, "", "item.taken")


@transaction.atomic
def put_in_new(actor, location, name, quantity, photo=None):
    """Put in something the catalogue doesn't know yet. It waits in the “Unsorted” group."""
    location = _open_place(actor, location)
    if _quantity(quantity) == 0:
        raise ValidationError("Enter how many you are putting in.")
    group, category = unsorted()
    item = _create_item(actor, [(location, quantity)], {"name": name, "category": category, "groups": [group]}, piece=False)
    if photo:
        _attach(actor, item, photo)
    return item


def unsorted():
    """The group and the category where scanned-in things wait for someone to sort them."""
    SiteSettings.load()
    site = SiteSettings.objects.select_for_update().get(pk=1)
    group = site.unsorted_group
    if not group or group.is_archived:
        group = Group.objects.active().filter(name__iexact="Unsorted").first()
        if not group:
            taken = Group.objects.filter(name__iexact="Unsorted").exists()
            group = Group.objects.create(name=f"Unsorted {uuid.uuid4().hex[:4]}" if taken else "Unsorted")
        site.unsorted_group = group
        site.save(update_fields=["unsorted_group"])
    # Nobody knows the details yet, so the category can't demand any.
    usable = [c for c in Category.objects.active().prefetch_related("fields")
              if Need.REQUIRED not in c.rules.values() and not any(f.required for f in c.fields.all())]
    category = next((c for c in usable if c.name.lower() == "miscellaneous"), None) \
        or next((c for c in usable if not c.by_piece), None) or next((c for c in usable if c.name.lower() == "unsorted"), None)
    if category is None:
        name = "Unsorted" if not Category.objects.filter(name__iexact="Unsorted").exists() else "Unsorted things"
        category = Category.objects.get_or_create(name=name)[0]
    return group, category


@transaction.atomic
def check_contents(actor, location, counts):
    """Record a count. `counts` is {item id: (expected, counted)}; differences correct the stock."""
    location = _open_place(actor, location)
    rows = {s.item_id: s for s in Stock.objects.select_related("item").filter(
        location=location, item__is_archived=False)}
    changes = {}
    for item_id, (expected, counted) in sorted(counts.items()):
        row = rows.get(item_id)
        if row is None:
            raise ValidationError("The contents changed while you were counting. Check again.")
        item = _lock(row.item)
        row.refresh_from_db(fields=["quantity"])
        if row.quantity != expected:
            raise ValidationError(f"Someone just changed {item}. Count it again.")
        if counted != row.quantity:
            _write_stock(item, [(location, _quantity(counted))])
            _check_single(item)
            _touch(actor, item)
            record(actor, "item.quantity", item, {str(location): [expected, counted]}, note="Found while checking")
            changes[str(item)] = [expected, counted]
    location.checked_at, location.checked_by = timezone.now(), actor.user
    Item.objects.filter(pk__in=[pk for pk in counts if pk in rows]).update(checked_at=location.checked_at)
    location.save(update_fields=["checked_at", "checked_by"])
    record(actor, "location.checked", location, changes, note="" if changes else "Everything was right")
    return len(changes)


@transaction.atomic
def add_numbered(actor, kind, room, count, cabinet=""):
    """Add several boxes, drawers or shelves at once, named by their number."""
    actor.require("locations.manage")
    if not 1 <= count <= 60:
        raise ValidationError("Add between 1 and 60 at a time.")
    if kind not in (Location.Kind.BOX, Location.Kind.DRAWER, Location.Kind.SHELF):
        raise ValidationError("Choose boxes, drawers or shelves.")
    return [save_entry(actor, Location, kind=kind, room=room, cabinet=cabinet, spot="") for _ in range(count)]


# --- Categories, groups and locations ---------------------------------------

CATEGORY_FIELDS = ["name", "icon", "logo", "colour", "tracking", "serial_numbers",
                   *(f"need_{name}" for name in Category.RULES if name != "serial_number")]
KINDS = {
    Category: ("catalogue.manage", "category", CATEGORY_FIELDS),
    Group: ("catalogue.manage", "group", ["name", "description"]),
    Location: ("locations.manage", "location", ["kind", "room", "cabinet", "spot"]),
}


def _settle_tracking(category, values, before):
    """Serial numbers and counting exclude each other, so one follows from the other."""
    if category.serial_numbers != Need.HIDDEN and "tracking" not in values:
        category.tracking = Category.Tracking.PIECES
    if not category.by_piece:
        if values.get("serial_numbers") == Need.REQUIRED:
            raise ValidationError({"serial_numbers": "Only things followed piece by piece can have serial numbers."})
        category.serial_numbers = Need.HIDDEN
    if before and category.serial_numbers == Need.REQUIRED and before["serial_numbers"] != Need.REQUIRED:
        items = Item.objects.filter(product__category=category)
        _check_can_be_single(items, "in this category")
        for item in items.filter(number=None):
            _give_number(item)
            item.save(update_fields=["number"])


def _save_details(category, fields):
    """`fields` is a list of dicts with label, kind, required and, for existing ones, id."""
    keep = []
    for order, data in enumerate(fields):
        field = category.fields.filter(pk=data["id"]).first() if data.get("id") else None
        field = field or CategoryField(category=category)
        field.label, field.kind, field.required, field.order = (
            data["label"].strip(), data["kind"], bool(data.get("required")), order)
        field.warn_days = data.get("warn_days") if field.kind == CategoryField.Kind.DATE else None
        field.full_clean()
        field.save()
        keep.append(field.pk)
    category.fields.exclude(pk__in=keep).delete()


def _details_picture(category):
    return [f"{f.label} ({f.get_kind_display().lower()}{', required' if f.required else ''})"
            for f in category.fields.all()]


@transaction.atomic
def save_entry(actor, model, instance=None, *, image=None, remove_image=False, details=None, **values):
    """Create or change a category, group or location. Categories can have a picture and extra details."""
    actor.require(KINDS[model][0])
    return _save_entry(actor, model, instance, image=image, remove_image=remove_image, details=details, **values)


def _save_entry(actor, model, instance=None, *, image=None, remove_image=False, details=None, **values):
    _, label, fields = KINDS[model]
    created = instance is None
    obj = model() if created else model.objects.select_for_update().get(pk=instance.pk)
    before = {} if created else snapshot(obj, fields)
    for name, value in values.items():
        if name not in fields:
            raise ValueError(name)
        setattr(obj, name, _clean(value))
    if model is Category:
        _settle_tracking(obj, values, before)
    unnamed = model is Location and not obj.spot and obj.kind != Location.Kind.PLACE
    if model is Location and not unnamed:
        obj.room, obj.cabinet, obj.spot = Location.tidy(obj.room, obj.cabinet, obj.spot)
    if unnamed and not created:
        obj.spot = f"{obj.get_kind_display()} {obj.pk}"
    elif unnamed:
        obj.spot = uuid.uuid4().hex  # replaced below, once the number is known
    obj.full_clean()
    obj.save()
    if unnamed and created:
        obj.spot = f"{obj.get_kind_display()} {obj.pk}"
        obj.full_clean()
        obj.save(update_fields=["spot"])
    changes = diff(before, snapshot(obj, fields))
    if model is Location and before and (moved := _rename_inside(before, obj)):
        changes["places inside it"] = [None, f"{moved} moved along"]
    if model is Category and details is not None:
        details_before = _details_picture(obj)
        _save_details(obj, details)
        if _details_picture(obj) != details_before:
            changes["extra details"] = [details_before, _details_picture(obj)]
    if model is Category and (image or remove_image):
        changes["picture"] = ["yes" if obj.image else "no", "yes" if image else "no"]
        if obj.image:
            delete_files_after_commit([(obj.image.storage, obj.image.name)])
        if image:
            obj.image.save("picture", clean_picture(image), save=False)
        else:
            obj.image = ""
        obj.save(update_fields=["image"])
    if created or changes:
        record(actor, f"{label}.created" if created else f"{label}.updated", obj, changes)
    return obj


def _rename_inside(before, place):
    """What is in a room or cabinet moves along when that gets another name. Returns how many."""
    if before["cabinet"]:
        return 0  # the lowest level
    if before["spot"]:
        inside = Location.objects.filter(room=before["room"], cabinet=before["spot"])
        now = {"room": place.room, "cabinet": place.spot}
        if place.cabinet and inside.exists():
            raise ValidationError({"cabinet": "There are boxes, drawers or shelves in this one, "
                                              "so it can't go inside another cabinet."})
    else:
        inside = Location.objects.filter(room=before["room"]).exclude(pk=place.pk)
        now = {"room": place.room}
        if place.spot:
            return 0  # it became a spot itself, so the rest stays where it is
    if (before["room"], before["spot"]) == (place.room, place.spot):
        return 0
    try:
        with transaction.atomic():
            return inside.update(**now)
    except IntegrityError as exc:
        raise ValidationError("There is already a place with this name that has the same things in it.") from exc


def places_inside(place):
    """What is in a room, cabinet or shelf, archived places too. They only have its name in common."""
    if place.cabinet:
        return Location.objects.none()  # the lowest level
    if place.spot:
        return Location.objects.filter(room=place.room, cabinet=place.spot)
    return Location.objects.filter(room=place.room).exclude(pk=place.pk)


def _nothing_inside(obj, places):
    """A place can't go while others are in it: they would keep the name of something that is gone."""
    names = [p.within_room or p.room for p in places[:4]]
    if names:
        more = " and more" if len(names) > 3 else ""
        raise ValidationError(f"“{obj}” still has other places in it: {'; '.join(names[:3])}{more}. "
                              "Choose those too, or move them first.")


def _in_use(obj):
    if isinstance(obj, Category):
        return Item.objects.active().filter(product__category=obj).exists()
    if isinstance(obj, Group):
        return False  # a group is only a way of looking at things
    return obj.stock.filter(quantity__gt=0).exists()


@transaction.atomic
def set_entry_archived(actor, obj, archived):
    capability, label, _ = KINDS[type(obj)]
    actor.require(capability)
    obj = type(obj).objects.select_for_update().get(pk=obj.pk)
    if obj.is_archived == archived:
        return obj
    if archived and _in_use(obj):
        raise ValidationError(f"“{obj}” still has items in it. Move or archive them first.")
    if archived and isinstance(obj, Location):
        _nothing_inside(obj, places_inside(obj).active())
    obj.is_archived = archived
    obj.save(update_fields=["is_archived"])
    record(actor, f"{label}.archived" if archived else f"{label}.restored", obj)
    return obj


@transaction.atomic
def delete_entry(actor, obj):
    capability, label, fields = KINDS[type(obj)]
    actor.require(capability)
    if isinstance(obj, Location):
        _nothing_inside(obj, places_inside(obj))
    gone = {k: [v, None] for k, v in snapshot(obj, fields).items()}
    if isinstance(obj, Group):
        gone["items"] = [obj.items.count(), None]  # they stay; only the group goes
    record(actor, f"{label}.deleted", obj, gone)
    try:
        with transaction.atomic():
            if isinstance(obj, Category):
                if obj.image:
                    delete_files_after_commit([(obj.image.storage, obj.image.name)])
            obj.delete()
    except ProtectedError as exc:
        # Raising here also rolls back the audit entry above.
        only_templates = isinstance(obj, Category) and not obj.products.exists()
        what = "templates" if only_templates else "items"
        raise ValidationError(f"“{obj}” is used by {what}, so it can't be deleted. "
                              f"Move those {what} first, or archive it instead.") from exc


# --- Saved filters ----------------------------------------------------------

@transaction.atomic
def save_filter(user, name, query):
    """Remember a combination of filters for this person. The same name replaces the old one."""
    if not query:
        raise ValidationError("Choose at least one filter first.")
    saved = SavedFilter.objects.filter(user=user, name__iexact=name.strip()).first() or SavedFilter(user=user)
    if saved.pk is None and user.saved_filters.count() >= 30:
        raise ValidationError("You can save up to 30 filters. Remove one first.")
    saved.name, saved.query = name.strip(), query
    saved.full_clean()
    saved.save()
    return saved
