---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.search

Finding items and models. Every word must match somewhere, and every filter must hold.

File: `src/inventory/search.py`, 380 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `find_items(*, text='', category=None, brand='', model=None, group=None, location=None, room='', cabinet='', stock='', serial='', condition='', attribute='', archived=False, with_given=False, alerts=None)` | The pieces and counted amounts that match. All filters can be combined. | [core.management.commands.ctl](core.management.commands.ctl.md), [documents.views](documents.views.md), [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md) | 50 |
| `find_models(*, with_new=False, **filters)` | One row for each model with something that matches. | [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md) | 139 |
| `models_without(filters)` | Models that match but have nothing to show for it: nothing was ever added. When looking for what runs low, the ones whose every piece was given out. | [inventory.views](inventory.views.md) | 172 |
| `with_pieces(models, filters)` | Fetch the matching pieces with their places and loans, as `shown` on every model. | [inventory.views](inventory.views.md) | 192 |
| `condition_choices(category=None)` | The names of the condition labels that something has now, and whether one of them stops taking. | [inventory.views](inventory.views.md) | 201 |
| `attribute_choices(category=None, chosen='')` | {attribute: [(filter, value)]} with the values that exist. Not those where nearly each has its own. | [inventory.views](inventory.views.md) | 215 |
| `condition_now(item)` | The condition label that fits what is there, or nothing. Needs `stock` and `open_loans`. | [documents.reports](documents.reports.md) | 256 |
| `none_label(product)` |  | [documents.reports](documents.reports.md) | 267 |
| `facts_of(product, variant)` | [(“Length”, “1m”)]: what makes this one different. What is always asked is there too when nobody knows it. | [inventory.views](inventory.views.md) | 271 |
| `class Line` | One kind of an item in the catalogue, such as the black ones of 1m. `shown` is for `model_places`. |  | 279 |
| `add_facts(models, alerts)` | Say in a few words what is special about each model of `with_pieces`: its versions, conditions and warnings. | [inventory.views](inventory.views.md) | 326 |
| `sort_items(items, text='')` |  | [core.management.commands.ctl](core.management.commands.ctl.md), [inventory.scan](inventory.scan.md) | 368 |
| `sort_models(models, sort='', text='')` | `sort` is a key from SORTS, with a leading “-” for descending. | [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md) | 373 |

Only used inside: `_contains`, `_none_like_it`, `_has_label`, `_has_value`, `_add_lines`, `_by_relevance`.


## Connections

- **Uses:** [inventory.alerts](inventory.alerts.md), [inventory.models](inventory.models.md), [inventory.places](inventory.places.md)
- **Used by:** [core.management.commands.ctl](core.management.commands.ctl.md), [documents.reports](documents.reports.md), [documents.views](documents.views.md), [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md)
- **Tests that touch it:** [tests.test_attention](tests.test_attention.md), [tests.test_inventory](tests.test_inventory.md), [tests.test_models_and_loans](tests.test_models_and_loans.md), [tests.test_places_and_address](tests.test_places_and_address.md), [tests.test_who_has_what](tests.test_who_has_what.md)
