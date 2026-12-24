---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.search

Finding items and models. Every word must match somewhere, and every filter must hold.

File: `src/inventory/search.py`, 162 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `find_items(*, text='', category=None, brand='', model=None, group=None, location=None, room='', cabinet='', stock='', serial='', archived=False, with_given=False)` | The pieces and counted amounts that match. All filters can be combined. | [core.management.commands.ctl](core.management.commands.ctl.md), [documents.views](documents.views.md), [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md) | 38 |
| `find_models(**filters)` | One row for each model with something that matches. | [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md) | 86 |
| `with_pieces(models, filters)` | Fetch the matching pieces with their places and loans, as `shown` on every model. | [inventory.views](inventory.views.md) | 134 |
| `sort_items(items, text='')` |  | [core.management.commands.ctl](core.management.commands.ctl.md), [inventory.scan](inventory.scan.md) | 150 |
| `sort_models(models, sort='', text='')` | `sort` is a key from SORTS, with a leading “-” for descending. | [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md) | 155 |

Only used inside: `_contains`, `_empty_models`, `_by_relevance`.


## Connections

- **Uses:** [inventory.models](inventory.models.md)
- **Used by:** [core.management.commands.ctl](core.management.commands.ctl.md), [documents.views](documents.views.md), [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md)
- **Tests that touch it:** [tests.test_inventory](tests.test_inventory.md), [tests.test_models_and_loans](tests.test_models_and_loans.md), [tests.test_places_and_address](tests.test_places_and_address.md), [tests.test_who_has_what](tests.test_who_has_what.md)
