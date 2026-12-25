---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.alerts

What runs low, and what else needs attention. Nothing here changes anything.

File: `src/inventory/alerts.py`, 223 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class Alert` |  |  | 14 |
| `places_in(place)` | The place itself, and everything inside it. |  | 28 |
| `inside(place)` | Which stock is in a place, or in anything inside it. | [inventory.attention](inventory.attention.md) | 38 |
| `at_hand()` | For items: something of it is in stock, or in use and coming back. | [inventory.search](inventory.search.md) | 43 |
| `find_alerts(products=None)` | Everything that runs low, the emptiest first. | [inventory.attention](inventory.attention.md), [inventory.models](inventory.models.md), [inventory.search](inventory.search.md), [inventory.views](inventory.views.md) | 49 |
| `find_gone(alerts)` | What ran out without a number to warn at, so that it isn't in `alerts`. As alerts too. | [inventory.attention](inventory.attention.md) | 134 |
| `class DateAlert` |  |  | 159 |
| `find_dates()` | Dates that come near, or have passed: batches, details of a category, and attributes. | [inventory.attention](inventory.attention.md) | 170 |
| `find_unchecked()` | What nobody checked for longer than its model allows, the longest ago first. | [inventory.attention](inventory.attention.md) | 206 |
| `find_stopped()` | What people can't take because of its condition, such as “To be repaired”. | [inventory.attention](inventory.attention.md) | 217 |

Only used inside: `_alerts`, `_is_on`, `_by_label`.


## Connections

- **Uses:** [inventory.models](inventory.models.md)
- **Used by:** [inventory.attention](inventory.attention.md), [inventory.models](inventory.models.md), [inventory.search](inventory.search.md), [inventory.views](inventory.views.md)
- **Tests that touch it:** [tests.test_attention](tests.test_attention.md), [tests.test_data_in_and_out](tests.test_data_in_and_out.md), [tests.test_details](tests.test_details.md), [tests.test_setups](tests.test_setups.md)
