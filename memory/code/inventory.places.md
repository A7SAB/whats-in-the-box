---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.places

Putting rooms, cabinets and what is in them in order for lists and suggestions.

File: `src/inventory/places.py`, 32 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `by_room(places)` | {room: [(cabinet or "", [places])]}. A cabinet comes first in its own group. | [inventory.views](inventory.views.md) | 12 |
| `place_names()` | Rooms and cabinets to suggest while typing. | [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md) | 26 |

Only used inside: `_natural`.


## Connections

- **Uses:** [inventory.models](inventory.models.md)
- **Used by:** [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md)
- **Tests that touch it:** [tests.test_places_and_address](tests.test_places_and_address.md)
