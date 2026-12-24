"""Putting rooms, cabinets and what is in them in order for lists and suggestions."""
import re

from .models import Location


def _natural(text):
    """Sort key that puts Box 9 before Box 10."""
    return [(0, int(part), "") if part.isdecimal() else (1, 0, part) for part in re.split(r"(\d+)", text.lower()) if part]


def by_room(places):
    """{room: [(cabinet or "", [places])]}. A cabinet comes first in its own group."""
    holds = {(p.room, p.cabinet) for p in places if p.cabinet}

    def group(place):
        return place.cabinet or (place.spot if (place.room, place.spot) in holds else "")

    rooms = {}
    for place in sorted(places, key=lambda p: (p.room.lower(), _natural(group(p)), p.is_archived, bool(p.cabinet),
                                               _natural(p.spot))):
        rooms.setdefault(place.room, {}).setdefault(group(place), []).append(place)
    return {room: list(groups.items()) for room, groups in rooms.items()}


def place_names():
    """Rooms and cabinets to suggest while typing."""
    places = Location.objects.active()
    cabinets = {*places.exclude(cabinet="").values_list("cabinet", flat=True),
                *places.filter(kind__in=["cabinet", "shelf"], cabinet="").exclude(spot="").values_list("spot", flat=True)}
    return {"room_names": places.order_by("room").values_list("room", flat=True).distinct(),
            "cabinet_names": sorted(cabinets, key=_natural)}
