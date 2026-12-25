---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.search

Finding items and models. Every word must match somewhere, and every filter must hold.

File: `src/inventory/search.py`, 317 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `find_items(*, text='', category=None, brand='', model=None, group=None, location=None, room='', cabinet='', stock='', serial='', condition='', attribute='', archived=False, with_given=False, alerts=None)` | The pieces and counted amounts that match. All filters can be combined. | [core.management.commands.ctl](core.management.commands.ctl.md), [documents.views](documents.views.md), [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md) | 44 |
| `find_models(*, with_new=False, **filters)` | One row for each model with something that matches. | [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md) | 133 |
| `models_without(filters)` | Models that match but have nothing to show for it: nothing was ever added. When looking for what runs low, the ones whose every piece was given out. | [inventory.views](inventory.views.md) | 166 |
| `with_pieces(models, filters)` | Fetch the matching pieces with their places and loans, as `shown` on every model. | [inventory.views](inventory.views.md) | 186 |
| `condition_choices(category=None)` | The names of the condition labels that something has now, and whether one of them stops taking. | [inventory.views](inventory.views.md) | 195 |
| `attribute_choices(category=None, chosen='')` | {attribute: [(filter, value)]} with the values that exist. Not those where nearly each has its own. | [inventory.views](inventory.views.md) | 209 |
| `condition_now(item)` | The condition label that fits what is there, or nothing. Needs `stock` and `open_loans`. | [documents.reports](documents.reports.md) | 250 |
| `none_label(product)` |  | [documents.reports](documents.reports.md) | 261 |
| `add_facts(models, alerts)` | Say in a few words what is special about each model of `with_pieces`: its versions, conditions and warnings. | [inventory.views](inventory.views.md) | 265 |
| `sort_items(items, text='')` |  | [core.management.commands.ctl](core.management.commands.ctl.md), [inventory.scan](inventory.scan.md) | 305 |
| `sort_models(models, sort='', text='')` | `sort` is a key from SORTS, with a leading “-” for descending. | [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md) | 310 |

Only used inside: `_contains`, `_none_like_it`, `_has_label`, `_has_value`, `_by_relevance`.


## Connections

- **Uses:** [inventory.alerts](inventory.alerts.md), [inventory.models](inventory.models.md)
- **Used by:** [core.management.commands.ctl](core.management.commands.ctl.md), [documents.reports](documents.reports.md), [documents.views](documents.views.md), [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md)
- **Tests that touch it:** [tests.test_attention](tests.test_attention.md), [tests.test_inventory](tests.test_inventory.md), [tests.test_models_and_loans](tests.test_models_and_loans.md), [tests.test_places_and_address](tests.test_places_and_address.md), [tests.test_who_has_what](tests.test_who_has_what.md)
