---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.scan

What opens when someone scans the QR label on a box, drawer or shelf.

File: `src/inventory/scan.py`, 272 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `place(request, number, action='')` |  |  | 60 |
| `place_public(request, number, code)` | Where a printed label leads. Looking needs no account; doing anything does. |  | 96 |
| `item_public(request, pk, code)` | What the label on a thing says to anybody: what it is and where it belongs. |  | 112 |
| `place_put(request, number)` |  |  | 128 |
| `place_take(request, number)` |  |  | 170 |
| `place_label(request, number)` | One tap for what nobody counts: it exists here, it runs low, or there is none. |  | 191 |
| `place_undo(request, number)` |  |  | 236 |
| `place_check(request, number)` |  |  | 261 |

Only used inside: `_amount`, `_contents`, `_suggest`, `_models_to_add`, `_public_contents`, `_to_take`, `_take_devices`, `_can_undo`, `_undo`.


## Connections

- **Uses:** [core.models](core.models.md), [core.web](core.web.md), [inventory.forms](inventory.forms.md), [inventory.models](inventory.models.md), [inventory.search](inventory.search.md), [inventory.services](inventory.services.md), [inventory.views](inventory.views.md)
