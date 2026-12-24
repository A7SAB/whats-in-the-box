"""Everything that changes the inventory.

The browser, the CLI and the CSV import all go through these functions, so
permissions, validation and the audit log work the same everywhere.
"""
import re
import uuid
from datetime import date

from django.core.exceptions import ValidationError
from django.db import connection, transaction
from django.db.models import ProtectedError, Sum
from django.utils import timezone

from audit.log import diff, record, snapshot
from core.models import SiteSettings

from .models import Attachment, Category, Group, Item, ItemType, Loan, Location, Need, Stock, TypeField
from .uploads import clean_picture, clean_upload

ITEM_FIELDS = ["name", "group", "type", "description", "unit", "manufacturer", "model_number", "part_number",
               "serial_number", "notes", "low_stock_at"]
MAX_QUANTITY = 1_000_000_000
MAX_ATTACHMENTS = 12


def _clean(value):
    return value.strip() if isinstance(value, str) else value


def _quantity(value):
    if not isinstance(value, int) or isinstance(value, bool) or value < 0 or value > MAX_QUANTITY:
        raise ValidationError("Quantity must be a whole number, zero or more.")
    return value


def _lock(item):
    return Item.objects.select_for_update().get(pk=item.pk)


def _touch(actor, item):
    item.updated_by = actor.user
    item.version += 1
    item.save()


def _stock_of(item):
    """{location: quantity}, keyed by the location itself so equal labels can't be confused."""
    return {s.location: s.quantity for s in item.stock.select_related("location")}


def _stock_changes(before, after):
    return {str(place): change for place, change in diff(before, after).items()}


# --- Object types ------------------------------------------------------------

GENERAL_TYPE = "General item"


def general_type():
    found = ItemType.objects.filter(name__iexact=GENERAL_TYPE).first() or ItemType.objects.active().first()
    return found or ItemType.objects.create(name=GENERAL_TYPE)


def _clean_extra(item, given):
    """Check the details that only this type has, and drop those it doesn't."""
    values, errors = {}, {}
    for field in item.type.fields.all():
        raw = given.get(field.key, "")
        value = str(raw).strip() if raw is not None else ""
        if not value:
            if field.required:
                errors[f"x_{field.key}"] = f"{field.label} is required for “{item.type}”."
            continue
        if field.kind == TypeField.Kind.NUMBER and not re.fullmatch(r"-?[0-9]{1,15}([.][0-9]{1,6})?", value):
            errors[f"x_{field.key}"] = f"{field.label} must be a number."
        elif field.kind == TypeField.Kind.DATE:
            try:
                value = date.fromisoformat(value).isoformat()
            except ValueError:
                errors[f"x_{field.key}"] = f"{field.label} must be a date such as 2027-03-31."
        elif len(value) > 200:
            errors[f"x_{field.key}"] = f"{field.label} can have up to 200 characters."
        values[field.key] = value
    return values, errors


def _serial_number_lock():
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(724502)")


def _check_type(item):
    """Enforce what the item's type asks for."""
    item.extra, errors = _clean_extra(item, item.extra or {})
    item.extra_text = " ".join(item.extra.values())
    for name, need in item.rules().items():
        if need == Need.REQUIRED and not getattr(item, name):
            label = Item._meta.get_field(name).verbose_name
            reason = item.type if item.type.rules[name] == Need.REQUIRED else item.category
            errors[name] = f"{label.capitalize()} is required for “{reason}”."
    if item.one_of_a_kind and item.serial_number:
        # The lock makes two people adding the same serial number at once take turns.
        _serial_number_lock()
        twin = Item.objects.one_of_a_kind().filter(serial_number__iexact=item.serial_number).exclude(pk=item.pk).first()
        if twin:
            errors["serial_number"] = f"Serial number {item.serial_number} is already recorded for “{twin}”."
    if errors:
        raise ValidationError(errors)


def _check_single(item):
    """A one-of-a-kind item exists once: in one place, or with one person."""
    if not item.one_of_a_kind:
        return
    held = sum(item.stock.values_list("quantity", flat=True)) + \
        sum(item.loans.open().values_list("quantity", flat=True))
    if held > 1:
        raise ValidationError(f"“{item}” is one particular object with its own serial number, so there can only be 1. "
                              "Add the others as items of their own.")


def _extra_labels(item):
    return {f.label: item.extra.get(f.key, "") for f in item.type.fields.all() if item.extra.get(f.key)}


@transaction.atomic
def save_type(actor, instance=None, *, fields=(), **values):
    """`fields` is a list of dicts with label, kind, required and, for existing ones, id."""
    actor.require("catalogue.manage")
    created = instance is None
    kind = ItemType() if created else ItemType.objects.select_for_update().get(pk=instance.pk)
    names = ["name", "description", "one_of_a_kind", *(f"need_{n}" for n in ItemType.RULES)]

    def picture():
        return {**snapshot(kind, names), "extra details": [
            f"{f.label} ({f.get_kind_display().lower()}{', required' if f.required else ''})" for f in kind.fields.all()]}

    before = {} if created else picture()
    for name, value in values.items():
        if name not in names:
            raise ValueError(name)
        setattr(kind, name, _clean(value))
    if kind.one_of_a_kind:
        kind.need_serial_number = Need.REQUIRED
        if not created:
            _check_can_be_single(kind.items.all(), "of this type")
    kind.full_clean()
    kind.save()
    keep = []
    for order, data in enumerate(fields):
        field = kind.fields.filter(pk=data["id"]).first() if data.get("id") else None
        field = field or TypeField(type=kind)
        field.label, field.kind, field.required, field.order = (
            data["label"].strip(), data["kind"], bool(data.get("required")), order)
        field.full_clean()
        field.save()
        keep.append(field.pk)
    kind.fields.exclude(pk__in=keep).delete()
    changes = diff(before, picture())
    if created or changes:
        record(actor, "itemtype.created" if created else "itemtype.updated", kind, changes)
    return kind


def _check_can_be_single(items, which):
    """Before asking for serial numbers, make sure that the existing items could answer."""
    _serial_number_lock()
    lent = dict(Loan.objects.open().filter(item__in=items).values_list("item").annotate(Sum("quantity")))
    rows = list(items.with_totals())
    if any(item.total + lent.get(item.pk, 0) > 1 for item in rows):
        raise ValidationError(f"Some items {which} have more than 1 piece in one record, so they can't each have a "
                              "serial number. Split or move them first.")
    serials = [item.serial_number.lower() for item in rows]
    others = Item.objects.one_of_a_kind().exclude(pk__in=[item.pk for item in rows])
    if "" in serials or len(serials) != len(set(serials)) or set(serials) & {
            n.lower() for n in others.values_list("serial_number", flat=True)}:
        raise ValidationError(f"Some items {which} have no serial number, or share one. Correct them first.")


# --- Items ------------------------------------------------------------------

@transaction.atomic
def create_item(actor, *, stock=(), **values):
    """`stock` is a list of (location, quantity)."""
    actor.require("items.add")
    return _create_item(actor, stock, values)


def _create_item(actor, stock, values):
    values.setdefault("type", None)
    values["type"] = values["type"] or general_type()
    item = Item(created_by=actor.user, updated_by=actor.user, **{k: _clean(v) for k, v in values.items()})
    item.full_clean()
    if item.group.is_archived or item.group.category.is_archived:
        raise ValidationError({"group": "This group is archived. Choose another one."})
    _check_type(item)
    item.save()
    _write_stock(item, stock)
    _check_single(item)
    changes = diff({}, snapshot(item, ITEM_FIELDS))
    changes = {k: v for k, v in changes.items() if v[1] not in ("", None)}
    changes.update({label: [None, value] for label, value in _extra_labels(item).items()})
    record(actor, "item.created", item, {**changes, "stock": [None, _describe(_stock_of(item))]})
    return item


@transaction.atomic
def update_item(actor, item, *, stock=None, expected_version=None, extra=None, **values):
    """Change details, and optionally replace the whole set of locations and quantities."""
    item = _lock(item)
    if expected_version is not None and item.version != expected_version:
        raise ValidationError("Someone else changed this item while you were editing it. "
                              "Open it again to see their changes, then redo yours.", code="conflict")
    before, stock_before = snapshot(item, ITEM_FIELDS), _stock_of(item)
    old_group, extra_before = item.group_id, _extra_labels(item)
    for name, value in values.items():
        if name not in ITEM_FIELDS:
            raise ValueError(name)
        setattr(item, name, _clean(value))
    if extra is not None:
        item.extra = {**item.extra, **extra}
    changes = diff(before, snapshot(item, ITEM_FIELDS))
    if changes or extra is not None:
        item.full_clean()
        _check_type(item)
        changes.update(diff(extra_before, _extra_labels(item)))
    if changes:
        actor.require("items.edit")
        if item.group_id != old_group and (item.group.is_archived or item.group.category.is_archived):
            raise ValidationError({"group": "This group is archived. Choose another one."})
    stock_after = stock_before
    if stock is not None:
        _write_stock(item, stock, replace=True)
        stock_after = _stock_of(item)
        if stock_after != stock_before:
            actor.require("stock.update")
    if stock is not None or "type" in changes or "group" in changes:
        _check_single(item)
    if changes or stock_after != stock_before:
        _touch(actor, item)
    if changes:
        record(actor, "item.updated", item, changes)
    if stock_after != stock_before:
        record(actor, "item.quantity", item, _stock_changes(stock_before, stock_after))
    return item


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
    return _adjust(actor, item, location, delta, note, "item.quantity")


def _adjust(actor, item, location, delta, note, action):
    if not isinstance(delta, int) or delta == 0:
        raise ValidationError("Enter how many to add or take.")
    item = _lock(item)
    if item.is_archived:
        raise ValidationError("This item is archived. Restore it before changing its stock.")
    row = Stock.objects.filter(item=item, location=location).first()
    before = row.quantity if row else 0
    after = before + delta
    if after < 0:
        raise ValidationError(f"There are only {before} at {location}, so you can't take {-delta}.")
    _write_stock(item, [(location, _quantity(after))])
    _check_single(item)
    _touch(actor, item)
    record(actor, action, item, {str(location): [before, after]}, note=note)
    return after


@transaction.atomic
def move_stock(actor, item, source, target, quantity, note=""):
    actor.require("stock.update")
    if source.pk == target.pk:
        raise ValidationError("Choose two different locations.")
    if _quantity(quantity) == 0:
        raise ValidationError("Enter how many to move.")
    item = _lock(item)
    if item.is_archived:
        raise ValidationError("This item is archived. Restore it before moving its stock.")
    before = _stock_of(item)
    here, there = before.get(source, 0), before.get(target, 0)
    if quantity > here:
        raise ValidationError(f"There are only {here} at {source}, so you can't move {quantity}.")
    _write_stock(item, [(source, here - quantity), (target, _quantity(there + quantity))])
    _touch(actor, item)
    record(actor, "item.moved", item, {str(source): [here, here - quantity],
                                       str(target): [there, there + quantity]}, note=note)


@transaction.atomic
def set_item_archived(actor, item, archived):
    actor.require("items.delete")
    item = _lock(item)
    if item.is_archived == archived:
        return item
    if not archived and (item.group.is_archived or item.group.category.is_archived):
        raise ValidationError(f"Restore the group “{item.group}” first.")
    if archived:
        _nothing_lent(item, "archiving")
    item.is_archived = archived
    _touch(actor, item)
    record(actor, "item.archived" if archived else "item.restored", item)
    return item


@transaction.atomic
def delete_item(actor, item):
    actor.require("items.delete")
    item = _lock(item)
    _nothing_lent(item, "deleting")
    record(actor, "item.deleted", item, {
        **{k: [v, None] for k, v in snapshot(item, ITEM_FIELDS).items() if v not in ("", None)},
        "stock": [_describe(_stock_of(item)), None]})
    files = [(a.file.storage, a.file.name) for a in item.attachments.all()]
    item.delete()
    _delete_files_after_commit(files)


def _delete_files_after_commit(files):
    for storage, name in files:
        transaction.on_commit(lambda storage=storage, name=name: storage.delete(name))


# --- Lending ----------------------------------------------------------------

def _nothing_lent(item, doing):
    loan = item.loans.open().first()
    if loan:
        raise ValidationError(f"{loan.person} still has {loan.quantity} of this. Record the return before {doing} it.")


@transaction.atomic
def lend(actor, item, location, quantity, person, due=None, note=""):
    actor.require("stock.update")
    if _quantity(quantity) == 0:
        raise ValidationError("Enter how many you are lending.")
    if due and due < timezone.localdate():
        raise ValidationError("The due date is in the past.")
    item = _lock(item)
    if item.is_archived:
        raise ValidationError("This item is archived. Restore it first.")
    here = Stock.objects.filter(item=item, location=location).values_list("quantity", flat=True).first() or 0
    if quantity > here:
        raise ValidationError(f"There are only {here} at {location}, so you can't lend {quantity}.")
    loan = Loan(item=item, quantity=quantity, person=person.strip(), source=location, due=due, note=note.strip(),
                lent_by=actor.user)
    loan.full_clean()
    _write_stock(item, [(location, here - quantity)])
    loan.save()
    _touch(actor, item)
    record(actor, "item.lent", item, {str(location): [here, here - quantity]},
           note=f"{quantity} to {loan.person}" + (f", due {due:%d %b %Y}" if due else ""))
    return loan


@transaction.atomic
def give_back(actor, loan, location=None):
    """Record a return, to where it came from or to another place."""
    actor.require("stock.update")
    item = _lock(loan.item)
    loan = Loan.objects.select_for_update().get(pk=loan.pk)
    if loan.returned_at:
        raise ValidationError("This return is already recorded.")
    location = location or loan.source
    here = Stock.objects.filter(item=item, location=location).values_list("quantity", flat=True).first() or 0
    loan.returned_at, loan.returned_by = timezone.now(), actor.user
    loan.save(update_fields=["returned_at", "returned_by"])
    _write_stock(item, [(location, _quantity(here + loan.quantity))])
    _touch(actor, item)
    record(actor, "item.returned", item, {str(location): [here, here + loan.quantity]},
           note=f"{loan.quantity} from {loan.person}")
    return loan


# --- Photos and files -------------------------------------------------------

@transaction.atomic
def add_attachment(actor, item, upload):
    if not actor.can("items.add"):
        actor.require("items.edit")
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
    record(actor, "attachment.removed", attachment.item, {"file": [attachment.name, None]})
    files = [(attachment.file.storage, attachment.file.name)]
    attachment.delete()
    _delete_files_after_commit(files)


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
    if item.one_of_a_kind:
        return _bring(actor, location, item)
    return _adjust(actor, item, location, quantity, "", "item.put")


def _bring(actor, location, item):
    """A one-of-a-kind item that turns up here must have left wherever it was."""
    item = _lock(item)
    if item.is_archived:
        raise ValidationError("This item is archived. Restore it before changing its stock.")
    for loan in item.loans.open().select_for_update():
        loan.returned_at, loan.returned_by = timezone.now(), actor.user
        loan.save(update_fields=["returned_at", "returned_by"])
        record(actor, "item.returned", item, note=f"{loan.quantity} from {loan.person}")
    before = _stock_of(item)
    _write_stock(item, [*((place, 0) for place in before if place != location), (location, 1)])
    after = _stock_of(item)
    if after != before:
        _touch(actor, item)
        record(actor, "item.put", item, _stock_changes(before, after))
    return 1


@transaction.atomic
def take_out(actor, location, item, quantity):
    location = _open_place(actor, location)
    if _quantity(quantity) == 0:
        raise ValidationError("Enter how many you are taking.")
    return _adjust(actor, item, location, -quantity, "", "item.taken")


@transaction.atomic
def put_in_new(actor, location, name, quantity, photo=None):
    """Put in something the catalogue doesn't know yet. It waits in the “Unsorted” group."""
    location = _open_place(actor, location)
    if _quantity(quantity) == 0:
        raise ValidationError("Enter how many you are putting in.")
    item = _create_item(actor, [(location, quantity)], {"name": name, "group": unsorted_group()})
    if photo:
        _attach(actor, item, photo)
    return item


def unsorted_group():
    SiteSettings.load()
    site = SiteSettings.objects.select_for_update().get(pk=1)
    group = site.unsorted_group
    # Things thrown in by scanning have no serial number yet, so their category can't demand one.
    usable = Category.objects.active().exclude(serial_numbers=Need.REQUIRED)
    if group and not group.is_archived and group.category in usable:
        return group
    category = (usable.filter(name__iexact="Miscellaneous").first() or usable.first()
                or Category.objects.create(name="Unsorted"))
    group = Group.objects.active().filter(category=category, name__iexact="Unsorted").first()
    group = group or Group.objects.create(category=category, name="Unsorted")
    site.unsorted_group = group
    site.save(update_fields=["unsorted_group"])
    return group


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
            _touch(actor, item)
            record(actor, "item.quantity", item, {str(location): [expected, counted]}, note="Found while checking")
            changes[str(item)] = [expected, counted]
    location.checked_at, location.checked_by = timezone.now(), actor.user
    location.save(update_fields=["checked_at", "checked_by"])
    record(actor, "location.checked", location, changes, note="" if changes else "Everything was right")
    return len(changes)


@transaction.atomic
def add_numbered(actor, kind, room, count):
    """Add several boxes or drawers at once, named by their number."""
    actor.require("locations.manage")
    if not 1 <= count <= 60:
        raise ValidationError("Add between 1 and 60 at a time.")
    if kind not in (Location.Kind.BOX, Location.Kind.DRAWER):
        raise ValidationError("Choose boxes or drawers.")
    return [save_entry(actor, Location, kind=kind, room=room, spot="") for _ in range(count)]


# --- Categories, groups and locations ---------------------------------------

KINDS = {
    Category: ("catalogue.manage", "category", ["name", "icon", "colour", "serial_numbers", "default_type"]),
    Group: ("catalogue.manage", "group", ["category", "name"]),
    Location: ("locations.manage", "location", ["kind", "room", "spot"]),
    ItemType: ("catalogue.manage", "itemtype", ["name"]),
}


def _check_category_serials(category, before):
    strict = category.default_type
    if category.serial_numbers != Need.REQUIRED:
        if strict and strict.one_of_a_kind:
            raise ValidationError({"serial_numbers": f"The usual object type “{strict}” always needs a serial number. "
                                                     "Choose Required, or another usual type."})
    elif before and before["serial_numbers"] != Need.REQUIRED:
        _check_can_be_single(Item.objects.filter(group__category=category), "in this category")


@transaction.atomic
def save_entry(actor, model, instance=None, *, image=None, remove_image=False, **values):
    """Create or change a category, group or location. Categories can have a picture."""
    capability, label, fields = KINDS[model]
    actor.require(capability)
    created = instance is None
    obj = model() if created else model.objects.select_for_update().get(pk=instance.pk)
    before = {} if created else snapshot(obj, fields)
    for name, value in values.items():
        if name not in fields:
            raise ValueError(name)
        setattr(obj, name, _clean(value))
    if model is Category:
        if created and "serial_numbers" not in values and obj.default_type and obj.default_type.one_of_a_kind:
            obj.serial_numbers = Need.REQUIRED
        _check_category_serials(obj, before)
    if model is Group and not created and obj.category.serial_numbers == Need.REQUIRED \
            and before["category"] != str(obj.category):
        _check_can_be_single(obj.items.all(), "in this group")
    unnamed = model is Location and obj.kind != Location.Kind.PLACE and not obj.spot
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
    if created and model is Category:
        # Gives every category somewhere to put things straight away.
        Group.objects.create(category=obj, name="General")
    changes = diff(before, snapshot(obj, fields))
    if model is Category and (image or remove_image):
        changes["picture"] = ["yes" if obj.image else "no", "yes" if image else "no"]
        if obj.image:
            _delete_files_after_commit([(obj.image.storage, obj.image.name)])
        if image:
            obj.image.save("picture", clean_picture(image), save=False)
        else:
            obj.image = ""
        obj.save(update_fields=["image"])
    if created or changes:
        record(actor, f"{label}.created" if created else f"{label}.updated", obj, changes)
    return obj


def _in_use(obj):
    if isinstance(obj, Category):
        return Item.objects.active().filter(group__category=obj).exists()
    if isinstance(obj, (Group, ItemType)):
        return obj.items.active().exists()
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
    obj.is_archived = archived
    obj.save(update_fields=["is_archived"])
    record(actor, f"{label}.archived" if archived else f"{label}.restored", obj)
    return obj


@transaction.atomic
def delete_entry(actor, obj):
    capability, label, fields = KINDS[type(obj)]
    actor.require(capability)
    record(actor, f"{label}.deleted", obj, {k: [v, None] for k, v in snapshot(obj, fields).items()})
    try:
        with transaction.atomic():
            if isinstance(obj, Category):
                obj.groups.all().delete()
                if obj.image:
                    _delete_files_after_commit([(obj.image.storage, obj.image.name)])
            obj.delete()
    except ProtectedError as exc:
        # Raising here also rolls back the audit entry above.
        raise ValidationError(f"“{obj}” is used by items, so it can't be deleted. "
                              "Move those items first, or archive it instead.") from exc
