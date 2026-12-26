"""The page Locations: the list, one place with its items, adding, and what to do with everything that is ticked.

Questions are pages of their own. With JavaScript, app.js shows them on top of the list instead.
"""
import time
import uuid

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST, require_safe

from core.web import needs

from . import arranging, services
from .models import Location, Stock
from .places import ICONS, flat, from_key, tree
from .views import MAX_TICKED, _number

UNDO_FOR = 600  # seconds
KINDS = [("place", "Room", "a room", "rooms"), ("cabinet", "Cabinet", "a cabinet", "cabinets"),
         ("shelf", "Shelf", "a shelf", "shelves"), ("box", "Box", "a box", "boxes"),
         ("drawer", "Drawer", "a drawer", "drawers")]


def _counted(**only):
    places = list(Location.objects.filter(**only).prefetch_related("stock"))
    for place in places:
        place.records = sum(1 for s in place.stock.all() if s.quantity)
    return places


def _choices(nodes, chosen="", reason=lambda node: "", items=False):
    """Places to choose from, for `partials/where.html`. For items it has to be a place with a number."""
    rows = []
    for node in nodes:
        value = (str(node.place.pk) if node.place else "") if items else node.key
        why = reason(node) or ("" if value else "Has no number")
        rows.append({"value": value, "node": node, "why": why, "chosen": not why and value == chosen})
    return rows


def _finish(request, done, back="locations", **where):
    """Say what happened, once, and remember how to take it back. It is kept on the server."""
    request.session["places_done"] = {**done, "id": uuid.uuid4().hex, "until": int(time.time()) + UNDO_FOR,
                                      "back": where.get("pk")}
    return redirect(back, **where)


def _just_done(request):
    done = request.session.get("places_done")
    if not done or done.get("seen") or done["until"] < time.time():
        return None
    request.session["places_done"] = {**done, "seen": True}
    return {"id": done["id"], "text": done["text"], "labels": ",".join(map(str, done.get("labels", []))),
            "can_undo": any(done.get(name) for name in ("places", "added", "archived", "stock"))}


def _errors(exc):
    """{field: text}, with "" for what belongs to no field."""
    if hasattr(exc, "error_dict"):
        return {name: " ".join(exc.message_dict[name]) for name in exc.error_dict}
    return {"": " ".join(exc.messages)}


@needs("locations.manage")
@require_safe
def locations(request):
    places = _counted()
    return render(request, "manage/locations.html", {
        "section": "locations", "rooms": tree(p for p in places if not p.is_archived), "done": _just_done(request),
        "archived": [p for p in places if p.is_archived]})


@needs("locations.manage")
def location_new(request):
    given = request.POST if request.method == "POST" else request.GET
    nodes = [node for node in flat(tree(Location.objects.active())) if node.can_hold]
    to = given.get("to", "")
    if not to and given.get("room"):  # “Add to …” in the list
        wanted = (given["room"], given.get("cabinet", ""))
        to = next((node.key for node in nodes if (node.room, node.cabinet) == wanted), "")
    kind = given.get("kind", "")
    if kind not in ICONS:
        kind = "place" if not nodes else "box" if from_key(to)[1] else "shelf"
    typed = {"kind": kind, "name": given.get("name", "")[:80], "count": given.get("count", "1")[:4],
             "to_new": to == "new", "to": to or (nodes[0].key if len(nodes) == 1 else ""),
             "new_room": given.get("new_room", "")[:80]}
    errors = {}
    if request.method == "POST":
        try:
            return _finish(request, arranging.add_places(
                request.actor, kind, name=typed["name"], count=_number(typed["count"].strip()) or 0, to=typed["to"],
                new_room=typed["new_room"]))
        except ValidationError as exc:
            errors = _errors(exc)
    return render(request, "manage/location_new.html", {
        "section": "locations", "typed": typed, "errors": errors, "problem": errors.get(""),
        "choices": _choices(nodes, typed["to"]),
        "kinds": [{"value": value, "label": label, "one": one, "many": many, "icon": ICONS[value]}
                  for value, label, one, many in KINDS]})


@needs("locations.manage")
def location_edit(request, pk):
    place = get_object_or_404(Location, pk=pk)
    typed, errors = {"name": place.short_name, "kind": place.kind}, {}
    if request.method == "POST":
        typed = {"name": request.POST.get("name", "")[:80], "kind": request.POST.get("kind", place.kind)}
        try:
            if typed["kind"] not in ICONS:
                raise ValidationError("Choose what it is.")
            return _finish(request, arranging.change_place(request.actor, place, **typed))
        except ValidationError as exc:
            errors = _errors(exc)
    return render(request, "manage/location_edit.html", {
        "section": "locations", "place": place, "typed": typed, "errors": errors, "problem": errors.get(""),
        "kinds": [("place", "Other place"), *((value, label) for value, label, _, _ in KINDS[1:])]})


# --- Everything that is ticked ------------------------------------------------

def _chosen(request):
    numbers = {_number(value) for part in request.POST.getlist("n") for value in part.split(",")} - {None}
    return list(Location.objects.filter(pk__in=sorted(numbers)[:MAX_TICKED]))


@needs("locations.manage")
@require_POST
def together(request):
    """First the question, and with `sure` the answer to it."""
    act, places = request.POST.get("do"), _chosen(request)
    if act != "delete":
        places = [p for p in places if not p.is_archived]
    if act not in {"move", "archive", "delete", "labels"} or not places:
        messages.error(request, "Tick the places first, and then choose what to do with them.")
        return redirect("locations")
    if act == "labels":
        request.actor.require("labels.print")
        request.session["label_targets"] = {"places": [p.pk for p in places]}
        return redirect("labels")
    problem = ""
    to, new_room = request.POST.get("to", ""), request.POST.get("new_room", "")[:80]
    if "sure" in request.POST:
        change = {"move": arranging.move_places, "archive": arranging.archive_places, "delete": arranging.delete_places}[act]
        try:
            return _finish(request, change(request.actor, places, to, new_room))
        except ValidationError as exc:
            problem = " ".join(exc.messages)
    ask = _ask_move if act == "move" else _ask_gone
    places.sort(key=lambda p: (len(p.path), p.pk))
    return render(request, f"manage/location_{'move' if act == 'move' else 'gone'}.html", {
        "section": "locations", "act": act, "places": places, "names": arranging.names(places), "problem": problem,
        "numbers": ",".join(str(p.pk) for p in places), "new_room": new_room, "to_new": to == "new",
        **ask(places, act, to)})


def _ask_move(places, act, to):
    moving, rooms = arranging.sort_out(places)
    going = {p.pk for p in moving}
    nodes = flat(tree(Location.objects.active()))
    full = [p for p in moving if services.places_inside(p).exists()]
    along = [node for node in nodes if node.place and node.place.pk in going]
    hidden = {id(node) for top in along for node in (top, *top.below)}
    homes = {(p.room, p.cabinet) for p in moving}

    def reason(node):
        if homes == {(node.room, node.cabinet)}:
            return "They are here now" if len(moving) > 1 else "It is here now"
        return "Too deep" if node.level and full else ""

    return {"moving": moving, "names": arranging.names(moving), "rooms": arranging.names(rooms), "many_rooms": len(rooms) > 1,
            "full": arranging.names(full), "inside": sum(len(node.below) for node in along),
            "choices": _choices([n for n in nodes if n.can_hold and id(n) not in hidden], to, reason)}


def _ask_gone(places, act, to):
    chosen = {p.pk for p in places}
    inside = {inner.pk: inner for place in places for inner in services.places_inside(place) if inner.pk not in chosen}
    others = [p for p in inside.values() if not p.is_archived]
    old = [p for p in inside.values() if p.is_archived] if act == "delete" else []
    kept = arranging.kept_for_records([*places, *old]) if act == "delete" else []
    full = Stock.objects.filter(location__in=[*chosen, *(p.pk for p in old)], quantity__gt=0)
    items = full.values("item").distinct().count()
    nodes = [n for n in flat(tree(Location.objects.active())) if not (n.place and n.place.pk in chosen)]
    return {"others": arranging.names(others), "other_count": len(others), "other_numbers": ",".join(str(p.pk) for p in others),
            "all_numbers": ",".join(str(pk) for pk in [*chosen, *(p.pk for p in others)]),
            "old": arranging.names(old), "kept": arranging.names(kept), "kept_count": len(kept),
            "may_archive": any(not p.is_archived for p in places),
            "items": items, "full": arranging.names([p for p in [*places, *old] if full.filter(location=p).exists()]),
            "choices": _choices(nodes, to, items=True) if items else []}


@needs("locations.manage")
@require_POST
def locations_undo(request):
    done = request.session.get("places_done") or {}
    if not done or done.get("id") != request.POST.get("id") or done["until"] < time.time():
        messages.error(request, "This can't be undone any more.")
        return redirect("locations")
    del request.session["places_done"]
    try:
        arranging.undo(request.actor, done)
    except ValidationError as exc:
        messages.error(request, " ".join(exc.messages))
    else:
        messages.success(request, "Undone. Everything is back where it was.")
    return redirect("location_items", done["back"]) if done["back"] else redirect("locations")


# --- One place ------------------------------------------------------------------

@needs("locations.manage")
def location_items(request, pk):
    """What lies in one place. Ticked items go to another place together."""
    place = get_object_or_404(Location, pk=pk)
    stock = list(Stock.objects.filter(location=place, quantity__gt=0, item__is_archived=False)
                 .select_related("item__product__category", "item__owner", "item__variant")
                 .order_by("item__product__name", "item__product", "item__number"))
    for row in stock:
        row.is_counted = not row.item.is_piece and not row.item.product.by_label
    if request.method == "POST":
        return _move_items(request, place, stock)
    nodes = flat(tree(_counted(is_archived=False)))
    here = next((node for node in nodes if node.place == place), None)
    return render(request, "manage/location_items.html", {
        "section": "locations", "place": place, "node": here, "stock": stock, "done": _just_done(request),
        "may_move": request.actor.can("stock.update") and not place.is_archived})


def _move_items(request, place, stock):
    request.actor.require("stock.update")
    numbers = {_number(value) for value in request.POST.getlist("item")}
    ticked = [row for row in stock if row.item_id in numbers]
    if not ticked:
        messages.error(request, "Tick the items first.")
        return redirect("location_items", place.pk)
    problem, to, new_room = "", request.POST.get("to", ""), request.POST.get("new_room", "")[:80]
    for row in ticked:
        row.typed = request.POST.get(f"amount_{row.item_id}", str(row.quantity)) if row.is_counted else str(row.quantity)
    if "sure" in request.POST:
        try:
            amounts = {row.item_id: _number(row.typed.strip()) or 0 for row in ticked}
            for row in ticked:
                if not 1 <= amounts[row.item_id] <= row.quantity:
                    raise ValidationError(f"{row.item}: choose between 1 and {row.quantity}.")
            done = arranging.move_items(request.actor, place, amounts, to, new_room)
            return _finish(request, done, "location_items", pk=place.pk)
        except ValidationError as exc:
            problem = " ".join(exc.messages)
    nodes = flat(tree(Location.objects.active()))
    return render(request, "manage/location_items_move.html", {
        "section": "locations", "place": place, "ticked": ticked, "problem": problem, "new_room": new_room,
        "to_new": to == "new",
        "choices": _choices(nodes, to, lambda node: "They are here now" if node.place == place else "", items=True)})
