---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.places

Putting rooms, cabinets and what is in them in order for lists and suggestions.

File: `src/inventory/places.py`, 117 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `natural(text)` | Sort key that puts Box 9 before Box 10. | [inventory.editing](inventory.editing.md), [inventory.forms](inventory.forms.md), [inventory.search](inventory.search.md) | 11 |
| `by_room(places)` | {room: [(cabinet or "", [places])]}. A cabinet comes first in its own group. | [inventory.views](inventory.views.md) | 16 |
| `place_names()` | Rooms and cabinets to suggest while typing. | [inventory.adding](inventory.adding.md), [inventory.views](inventory.views.md) | 30 |
| `class Node` | A room, or something in it, as the page Locations shows it. |  | 40 |
| `tree(places)` | The rooms, each with what is in it in `kids`. | [inventory.arranging](inventory.arranging.md), [inventory.location_views](inventory.location_views.md) | 85 |
| `flat(rooms)` |  | [inventory.arranging](inventory.arranging.md), [inventory.location_views](inventory.location_views.md) | 110 |
| `from_key(key)` | (room, cabinet) of `Node.key`, whatever somebody sends. | [inventory.arranging](inventory.arranging.md), [inventory.location_views](inventory.location_views.md) | 114 |


## Connections

- **Uses:** [inventory.models](inventory.models.md)
- **Used by:** [inventory.adding](inventory.adding.md), [inventory.arranging](inventory.arranging.md), [inventory.editing](inventory.editing.md), [inventory.forms](inventory.forms.md), [inventory.location_views](inventory.location_views.md), [inventory.search](inventory.search.md), [inventory.views](inventory.views.md)
- **Tests that touch it:** [tests.test_locations_together](tests.test_locations_together.md), [tests.test_places_and_address](tests.test_places_and_address.md)
