"""Places, several at once: add, move, archive, restore, delete, and take the last step back.

Each function changes everything or nothing. Those that can be undone return what `undo` needs, as plain
data that fits in the session: `text` for the message, `places` with where each one was and is now, `added`
and `archived` with their numbers, and `stock` with what was moved.
"""
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from audit.log import diff, record
from core import limits

from . import services
from .models import Item, Loan, Location, Stock
from .places import flat, from_key, tree

MAX_AT_ONCE = 60
WHERE = ["kind", "room", "cabinet", "spot"]
CHANGED = "Somebody changed this meanwhile, so it can't be undone any more."


def names(places):
    """“Shelf 7, Shelf 8 and Shelf 9”, but not forty of them."""
    each = [place.short_name for place in places]
    if len(each) > 6:
        return f"{', '.join(each[:5])} and {len(each) - 5} more"
    return " and ".join(filter(None, [", ".join(each[:-1]), each[-1]])) if each else ""


def _locked(places, **only):
    found = list(Location.objects.select_for_update().filter(pk__in=[p.pk for p in places], **only).order_by("pk"))
    if not found:
        raise ValidationError("Tick the places first.")
    return found


def _where(places):
    return {place.pk: [getattr(place, name) for name in WHERE] for place in places}


def _with_inside(places):
    found = {place.pk: place for place in places}
    for place in places:
        found.update({inner.pk: inner for inner in services.places_inside(place)})
    return list(found.values())


def _changed_places(before):
    now = _where(Location.objects.filter(pk__in=before))
    return [[pk, was, now[pk]] for pk, was in before.items() if was != now[pk]]


def _fits(name):
    """Said here, because the name of a place is the field “room” for one and “spot” for another."""
    return limits.check(name.strip(), limits.of(Location, "spot"))


def _name(text):
    try:
        return _fits(text)
    except ValidationError as exc:
        raise ValidationError({"name": exc.messages}) from exc


def _new_room(actor, name):
    try:
        name = _fits(name)
    except ValidationError as exc:
        raise ValidationError(f"The name of the new room is too long. {exc.messages[0]}") from exc
    if not name:
        raise ValidationError("Give the new room a name.")
    if Location.objects.filter(room__iexact=name).exists():
        raise ValidationError(f"There is already a room called “{name}”.")
    return services.save_entry(actor, Location, kind=Location.Kind.PLACE, room=name)


def _check_free(room, cabinet, spot, but=None):
    """The database refuses doubles too, but can't say which one or where."""
    path = Location.tidy(room, cabinet, spot)
    twin = Location.objects.filter(room__iexact=path[0], cabinet__iexact=path[1], spot__iexact=path[2]) \
        .exclude(pk=but).first()
    if twin:
        where = f" in {twin.inside}" if twin.inside else ""
        advice = "It is archived: restore it, or use another name." if twin.is_archived \
            else "Use another name, or rename that one first."
        raise ValidationError(f"There is already a “{twin.short_name}”{where}. {advice}")


def _holder(actor, to, new_room=""):
    """(room, cabinet) to put places in, and the room that was made for it."""
    if to == "new":
        room = _new_room(actor, new_room)
        return room.room, "", [room.pk]
    room, cabinet = from_key(to)
    if not any(node.can_hold and (node.room, node.cabinet) == (room, cabinet)
               for node in flat(tree(Location.objects.active()))):
        raise ValidationError("Choose a place first.")
    return room, cabinet, []


def _shelf(actor, to, new_room, without):
    """The place to put items in, and the room that was made for it."""
    if to == "new":
        room = _new_room(actor, new_room)
        return room, [room.pk]
    place = Location.objects.active().filter(pk=to).first() if to.isascii() and to.isdigit() and len(to) < 10 else None
    if place is None or place.pk in {p.pk for p in without}:
        raise ValidationError("Choose a place first.")
    return place, []


# --- Adding and changing ------------------------------------------------------

@transaction.atomic
def add_places(actor, kind, *, name="", count=1, to="", new_room=""):
    actor.require("locations.manage")
    name = _name(name)
    if kind == Location.Kind.PLACE:
        if not name:
            raise ValidationError({"name": "Give the room a name."})
        _check_free(name, "", "")
        made, added = [services.save_entry(actor, Location, kind=kind, room=name)], []
        text = f"Added {name}."
    else:
        if not 1 <= count <= MAX_AT_ONCE:
            raise ValidationError({"count": f"Add between 1 and {MAX_AT_ONCE} at a time."})
        if name and count > 1:
            raise ValidationError({"name": "Leave the name empty to add several. Each gets its number as its name."})
        room, cabinet, added = _holder(actor, to, new_room)
        if name:
            _check_free(room, cabinet, name)
        made = [services.save_entry(actor, Location, kind=kind, room=room, cabinet=cabinet, spot=name) for _ in range(count)]
        text = f"Added {names(made)} to {made[0].inside}."
    return {"text": text, "added": [place.pk for place in made] + added, "labels": [place.pk for place in made]}


@transaction.atomic
def change_place(actor, place, *, name, kind=None):
    """Its name and what it is. Where it is, is for `move_places`."""
    actor.require("locations.manage")
    place, name = _locked([place])[0], _name(name)
    before = _where(_with_inside([place]))
    if not place.spot:
        if not name:
            raise ValidationError({"name": "Give the room a name."})
        _check_free(name, "", "", but=place.pk)
        saved = services.save_entry(actor, Location, place, room=name)
    else:
        kind = kind or place.kind
        if not name and kind == Location.Kind.PLACE:
            raise ValidationError({"name": "Give it a name."})
        if name:
            _check_free(place.room, place.cabinet, name, but=place.pk)
        saved = services.save_entry(actor, Location, place, spot=name, kind=kind)
    return {"text": f"Saved {saved.short_name}.", "places": _changed_places(before)}


# --- Together -----------------------------------------------------------------

def sort_out(places):
    """What moves by itself, and the rooms, which can't move. A box goes along with its cabinet."""
    rooms = [p for p in places if not p.spot]
    cabinets = {(p.room, p.spot) for p in places if p.spot and not p.cabinet}
    return [p for p in places if p.spot and not (p.cabinet and (p.room, p.cabinet) in cabinets)], rooms


@transaction.atomic
def move_places(actor, places, to, new_room=""):
    actor.require("locations.manage")
    moving, _ = sort_out(_locked(places, is_archived=False))
    if not moving:
        raise ValidationError("Rooms can't go inside another place. Tick what is in them instead.")
    room, cabinet, added = _holder(actor, to, new_room)
    if cabinet:
        if any((p.room, p.cabinet, p.spot) == (room, "", cabinet) for p in moving):
            raise ValidationError(f"“{cabinet}” can't go inside itself.")
        full = [p for p in moving if services.places_inside(p).exists()]
        if full:
            raise ValidationError(f"There are other places in {names(full)}, so that can only go straight into a room.")
    before = _where(_with_inside(moving))
    for place in moving:
        _check_free(room, cabinet, place.spot, but=place.pk)
        services.save_entry(actor, Location, place, room=room, cabinet=cabinet, spot=place.spot)
    where = ", ".join(filter(None, [room, cabinet]))
    return {"text": f"Moved {names(moving)} to {where}.", "places": _changed_places(before), "added": added}


def _empty(actor, places, to, new_room, note):
    """Move everything that is in these places to one other place."""
    rows = list(Stock.objects.filter(location__in=places, quantity__gt=0).select_related("location").order_by("item_id", "pk"))
    if not rows:
        return [], []
    target, added = _shelf(actor, to, new_room, places)
    moved = []
    for row in rows:
        had = services._move_stock(actor, Item(pk=row.item_id), row.location, target, row.quantity, note, archived_too=True)
        moved.append([row.item_id, row.location_id, target.pk, row.quantity, had])
    return moved, added


def _deepest_first(places):
    return sorted(places, key=lambda p: (-len(p.path), p.pk))


@transaction.atomic
def archive_places(actor, places, to="", new_room=""):
    actor.require("locations.manage")
    places = _locked(places, is_archived=False)
    moved, added = _empty(actor, places, to, new_room, "Its place was archived")
    for place in _deepest_first(places):
        services.set_entry_archived(actor, place, True)
    return {"text": f"Archived {names(places)}.", "archived": [p.pk for p in places], "stock": moved, "added": added}


@transaction.atomic
def restore_place(actor, place):
    """With the cabinet and the room it is in, because it can't be in something that is archived."""
    actor.require("locations.manage")
    around = Location.objects.filter(room=place.room, cabinet="", spot__in={"", place.cabinet}, is_archived=True)
    for outer in around.exclude(pk=place.pk):
        services.set_entry_archived(actor, outer, False)
    return services.set_entry_archived(actor, place, False)


def kept_for_records(places):
    """The places that can't be deleted, because something was borrowed from there or belongs there."""
    pks = [p.pk for p in places]
    elsewhere = Stock.objects.exclude(location__in=pks).values("item")
    full = Stock.objects.filter(location__in=pks, quantity__gt=0).values("item")  # goes to another place
    held = {*Loan.objects.filter(source__in=pks).values_list("source", flat=True),
            *Stock.objects.filter(location__in=pks, quantity=0).exclude(item__in=elsewhere).exclude(item__in=full)
            .values_list("location", flat=True)}
    return [p for p in places if p.pk in held]


@transaction.atomic
def delete_places(actor, places, to="", new_room=""):
    """For good. What is archived inside them goes too. What isn't has to be chosen as well."""
    actor.require("locations.manage")
    places = _locked(places)
    chosen = {p.pk for p in places}
    places += [p for p in _with_inside(places) if p.is_archived and p.pk not in chosen]
    if kept := kept_for_records(places):
        raise ValidationError(f"{names(kept)} can't be deleted, because the records of items still need "
                              f"{'it' if len(kept) == 1 else 'them'}. Archive instead.")
    _empty(actor, places, to, new_room, "Its place was deleted")
    # Only a memory of where things were, and each of them has another place now.
    Stock.objects.filter(location__in=places, quantity=0).delete()
    for place in _deepest_first(places):
        services.delete_entry(actor, place)
    return {"text": f"Deleted {names(places)}."}


@transaction.atomic
def move_items(actor, place, amounts, to, new_room=""):
    """`amounts` is {item number: how many}, for items that are in this place."""
    actor.require("stock.update")
    if not amounts:
        raise ValidationError("Tick the items first.")
    if to == "new":
        actor.require("locations.manage")
    target, added = _shelf(actor, to, new_room, [place])
    here = set(Stock.objects.filter(location=place, quantity__gt=0, item__in=amounts).values_list("item", flat=True))
    if here != set(amounts):
        raise ValidationError("Some of these are not here any more. Look at the list again.")
    moved = [[pk, place.pk, target.pk, quantity, services._move_stock(actor, Item(pk=pk), place, target, quantity)]
             for pk, quantity in sorted(amounts.items())]
    return {"text": f"Moved {len(moved)} item{'' if len(moved) == 1 else 's'} to {target}.", "stock": moved, "added": added}


# --- One step back ------------------------------------------------------------

@transaction.atomic
def undo(actor, done):
    actor.require("locations.manage")
    pks = {*done.get("archived", []), *done.get("added", []), *(pk for pk, _, _ in done.get("places", [])),
           *(pk for row in done.get("stock", []) for pk in row[1:3])}
    places = {p.pk: p for p in Location.objects.select_for_update().filter(pk__in=pks).order_by("pk")}
    if len(places) != len(pks):
        raise ValidationError(CHANGED)
    for pk in done.get("archived", []):
        services.set_entry_archived(actor, places[pk], False)
        places[pk].is_archived = False
    for item, source, target, quantity, had in reversed(done.get("stock", [])):
        thing = Item.objects.with_product().filter(pk=item).first()
        if thing is None:
            raise ValidationError(CHANGED)
        label_only = thing.product.by_label and not thing.is_piece
        services._move_stock(actor, thing, places[target], places[source], quantity, "Undone", archived_too=True,
                             leave=label_only and bool(had))
    _put_back(actor, places, done.get("places", []))
    added = [places[pk] for pk in done.get("added", [])]
    if added:
        if not kept_for_records(added):  # only a memory of what went back
            Stock.objects.filter(location__in=added, quantity=0).delete()
        for place in _deepest_first(added):
            services.delete_entry(actor, place)


def _put_back(actor, places, rows):
    try:
        with transaction.atomic():
            for pk, before, after in rows:
                place = places[pk]
                if _where([place])[pk] != after:
                    raise ValidationError(CHANGED)
                for name, value in zip(WHERE, before, strict=True):
                    setattr(place, name, value)
                place.save(update_fields=WHERE)
                record(actor, "location.updated", place,
                       diff(dict(zip(WHERE, after, strict=True)), dict(zip(WHERE, before, strict=True))), note="Undone")
    except IntegrityError as exc:
        raise ValidationError(CHANGED) from exc
