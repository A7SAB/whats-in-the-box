---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.own_choices

Dividing the lists of choices that all items shared.

Until 1.7 the choices belonged to the name of an attribute, so the types of a drill were offered for a cable. Now each
model has its own. Used by migration 0020 and when an older inventory backup is restored. Don't change it later.

File: `src/inventory/own_choices.py`, 37 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `give_own_choices(ProductAttribute, Variant, Item, shared)` | `shared` has the old lists: {number of the attribute: [{"name", "colour"}]}. A migration gives its own tables. | [core.archives](core.archives.md) | 8 |

Only used inside: `_used`, `_of_template`.


## Connections

- **Uses:** nothing else in the project
- **Used by:** [core.archives](core.archives.md)
- **Tests that touch it:** [tests.test_details](tests.test_details.md)
