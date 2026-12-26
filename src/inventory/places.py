"""Putting rooms, cabinets and what is in them in order for lists and suggestions."""
import re
from dataclasses import dataclass, field
from urllib.parse import parse_qsl, urlencode

from .models import Location

ICONS = {"place": "house", "cabinet": "library", "shelf": "layers", "box": "package", "drawer": "archive"}


def natural(text):
    """Sort key that puts Box 9 before Box 10."""
    return [(0, int(part), "") if part.isdecimal() else (1, 0, part) for part in re.split(r"(\d+)", text.lower()) if part]


def by_room(places):
    """{room: [(cabinet or "", [places])]}. A cabinet comes first in its own group."""
    holds = {(p.room, p.cabinet) for p in places if p.cabinet}

    def group(place):
        return place.cabinet or (place.spot if (place.room, place.spot) in holds else "")

    rooms = {}
    for place in sorted(places, key=lambda p: (p.room.lower(), natural(group(p)), p.is_archived, bool(p.cabinet),
                                               natural(p.spot))):
        rooms.setdefault(place.room, {}).setdefault(group(place), []).append(place)
    return {room: list(groups.items()) for room, groups in rooms.items()}


def place_names():
    """Rooms and cabinets to suggest while typing."""
    places = Location.objects.active()
    cabinets = {*places.exclude(cabinet="").values_list("cabinet", flat=True),
                *places.filter(kind__in=["cabinet", "shelf"], cabinet="").exclude(spot="").values_list("spot", flat=True)}
    return {"room_names": places.order_by("room").values_list("room", flat=True).distinct(),
            "cabinet_names": sorted(cabinets, key=natural)}


@dataclass
class Node:
    """A room, or something in it, as the page Locations shows it.

    Only the names say what is in what, so a room or cabinet can exist without a record of its own:
    then `place` is empty, and there is no number or label for it.
    """

    name: str
    room: str
    cabinet: str = ""  # what somebody chooses to put something in here; empty for a room
    level: int = 0
    place: Location | None = None
    kids: list = field(default_factory=list)

    @property
    def icon(self):
        return ICONS[self.place.kind if self.place else "cabinet" if self.level else "place"] \
            if self.level else ICONS["place"]

    @property
    def path(self):
        return ", ".join(self.place.path) if self.place else ", ".join(filter(None, [self.room, self.cabinet]))

    @property
    def key(self):
        return urlencode({"room": self.room, "cabinet": self.cabinet})

    @property
    def can_hold(self):
        """Three levels are the most, and nobody looks for a box in a drawer."""
        return self.level == 0 or self.level == 1 and (bool(self.kids) or self.place.kind in {"cabinet", "shelf"})

    @property
    def below(self):
        return [node for kid in self.kids for node in (kid, *kid.below)]

    @property
    def numbers_inside(self):
        return [node.place.pk for node in self.below if node.place]

    @property
    def records(self):
        return getattr(self.place, "records", 0) + sum(kid.records for kid in self.kids)


def tree(places):
    """The rooms, each with what is in it in `kids`."""
    rooms, cabinets = {}, {}

    def room_of(name):
        return rooms.setdefault(name, Node(name, name))

    def cabinet_of(room, name):
        if (room, name) not in cabinets:
            cabinets[room, name] = Node(name, room, name, 1)
            room_of(room).kids.append(cabinets[room, name])
        return cabinets[room, name]

    for place in places:
        if place.cabinet:
            cabinet_of(place.room, place.cabinet).kids.append(Node(place.spot, place.room, place.cabinet, 2, place))
        elif place.spot:
            cabinet_of(place.room, place.spot).place = place
        else:
            room_of(place.room).place = place
    for node in (*rooms.values(), *cabinets.values()):
        node.kids.sort(key=lambda kid: natural(kid.name))
    return sorted(rooms.values(), key=lambda node: natural(node.name))


def flat(rooms):
    return [node for room in rooms for node in (room, *room.below)]


def from_key(key):
    """(room, cabinet) of `Node.key`, whatever somebody sends."""
    chosen = dict(parse_qsl(key))
    return chosen.get("room", ""), chosen.get("cabinet", "")
