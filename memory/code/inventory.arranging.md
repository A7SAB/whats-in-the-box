---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.arranging

Places, several at once: add, move, archive, restore, delete, and take the last step back.

Each function changes everything or nothing. Those that can be undone return what `undo` needs, as plain
data that fits in the session: `text` for the message, `places` with where each one was and is now, `added`
and `archived` with their numbers, and `stock` with what was moved.

File: `src/inventory/arranging.py`, 297 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `names(places)` | “Shelf 7, Shelf 8 and Shelf 9”, but not forty of them. | [inventory.location_views](inventory.location_views.md) | 21 |
| `add_places(actor, kind, *, name='', count=1, to='', new_room='')` |  | [inventory.location_views](inventory.location_views.md) | 99 |
| `change_place(actor, place, *, name, kind=None)` | Its name and what it is. Where it is, is for `move_places`. | [inventory.location_views](inventory.location_views.md) | 122 |
| `sort_out(places)` | What moves by itself, and the rooms, which can't move. A box goes along with its cabinet. | [inventory.location_views](inventory.location_views.md) | 144 |
| `move_places(actor, places, to, new_room='')` |  | [inventory.location_views](inventory.location_views.md) | 152 |
| `archive_places(actor, places, to='', new_room='')` |  | [inventory.location_views](inventory.location_views.md) | 190 |
| `restore_place(actor, place)` | With the cabinet and the room it is in, because it can't be in something that is archived. | [inventory.views](inventory.views.md) | 200 |
| `kept_for_records(places)` | The places that can't be deleted, because something was borrowed from there or belongs there. | [inventory.location_views](inventory.location_views.md) | 209 |
| `delete_places(actor, places, to='', new_room='')` | For good. What is archived inside them goes too. What isn't has to be chosen as well. | [inventory.location_views](inventory.location_views.md) | 221 |
| `move_items(actor, place, amounts, to, new_room='')` | `amounts` is {item number: how many}, for items that are in this place. | [inventory.location_views](inventory.location_views.md) | 239 |
| `undo(actor, done)` |  | [inventory.location_views](inventory.location_views.md) | 258 |

Only used inside: `_locked`, `_where`, `_with_inside`, `_changed_places`, `_new_room`, `_check_free`, `_holder`, `_shelf`, `_empty`, `_deepest_first`, `_put_back`.


## Connections

- **Uses:** [audit.log](audit.log.md), [inventory.models](inventory.models.md), [inventory.places](inventory.places.md), [inventory.services](inventory.services.md)
- **Used by:** [inventory.location_views](inventory.location_views.md), [inventory.views](inventory.views.md)
- **Tests that touch it:** [tests.test_access](tests.test_access.md), [tests.test_locations_together](tests.test_locations_together.md)
