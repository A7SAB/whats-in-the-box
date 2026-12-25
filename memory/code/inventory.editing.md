---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.editing

The page “Edit” of an item: its name, which details are asked, and what there is of it, all in one place.

File: `src/inventory/editing.py`, 185 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class DetailsForm(forms.Form)` | Which details are always asked, and the value of what is the same for all. |  | 21 |
| `class LineForm(forms.Form)` | One record: what is different about it, and where it is. |  | 53 |
| `model_edit(request, pk)` |  |  | 117 |

Only used inside: `_save`.


## Connections

- **Uses:** [core.web](core.web.md), [inventory.adding](inventory.adding.md), [inventory.forms](inventory.forms.md), [inventory.models](inventory.models.md), [inventory.places](inventory.places.md), [inventory.services](inventory.services.md), [inventory.setups](inventory.setups.md)
