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
| `natural(text)` | Sort key that puts Box 9 before Box 10. | [inventory.editing](inventory.editing.md), [inventory.forms](inventory.forms.md), [inventory.search](inventory.search.md) | 7 |
| `by_room(places)` | {room: [(cabinet or "", [places])]}. A cabinet comes first in its own group. | [inventory.views](inventory.views.md) | 12 |
| `place_names()` | Rooms and cabinets to suggest while typing. | [inventory.adding](inventory.adding.md), [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md) | 26 |


## Connections

- **Uses:** [inventory.models](inventory.models.md)
- **Used by:** [inventory.adding](inventory.adding.md), [inventory.editing](inventory.editing.md), [inventory.forms](inventory.forms.md), [inventory.scan](inventory.scan.md), [inventory.search](inventory.search.md), [inventory.views](inventory.views.md)
- **Tests that touch it:** [tests.test_places_and_address](tests.test_places_and_address.md)
