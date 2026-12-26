---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.location_views

The page Locations: the list, one place with its items, adding, and what to do with everything that is ticked.

Questions are pages of their own. With JavaScript, app.js shows them on top of the list instead.

File: `src/inventory/location_views.py`, 255 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `locations(request)` |  |  | 68 |
| `location_new(request)` |  |  | 76 |
| `location_edit(request, pk)` |  |  | 105 |
| `together(request)` | First the question, and with `sure` the answer to it. |  | 130 |
| `locations_undo(request)` |  |  | 196 |
| `location_items(request, pk)` | What lies in one place. Ticked items go to another place together. |  | 214 |

Only used inside: `_counted`, `_choices`, `_finish`, `_just_done`, `_errors`, `_chosen`, `_ask_move`, `_ask_gone`, `_move_items`.


## Connections

- **Uses:** [core.web](core.web.md), [inventory.arranging](inventory.arranging.md), [inventory.models](inventory.models.md), [inventory.places](inventory.places.md), [inventory.services](inventory.services.md), [inventory.views](inventory.views.md)
