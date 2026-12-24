---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.scan

What opens when someone scans the QR label on a box, drawer or shelf.

File: `src/inventory/scan.py`, 265 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `place(request, number, action='')` |  |  | 59 |
| `place_public(request, number, code)` | Where a printed label leads. Looking needs no account; doing anything does. |  | 95 |
| `item_public(request, pk, code)` | What the label on a thing says to anybody: what it is and where it belongs. |  | 111 |
| `place_put(request, number)` |  |  | 127 |
| `place_take(request, number)` |  |  | 163 |
| `place_undo(request, number)` |  |  | 212 |
| `place_check(request, number)` |  |  | 237 |
| `add_numbered(request)` |  |  | 254 |

Only used inside: `_amount`, `_contents`, `_suggest`, `_models_to_add`, `_public_contents`, `_to_take`, `_take_devices`, `_can_undo`, `_undo`.


## Connections

- **Uses:** [core.models](core.models.md), [core.web](core.web.md), [inventory.forms](inventory.forms.md), [inventory.models](inventory.models.md), [inventory.places](inventory.places.md), [inventory.search](inventory.search.md), [inventory.services](inventory.services.md), [inventory.views](inventory.views.md)
