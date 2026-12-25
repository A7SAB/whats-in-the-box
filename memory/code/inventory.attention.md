---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.attention

The page “Needs attention”: what runs low, ran out, expires, can't be used or wasn't checked. It changes nothing.

File: `src/inventory/attention.py`, 79 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `low_and_gone()` | (what runs low, what isn't there at all). Together they are what to buy or refill. |  | 18 |
| `to_buy()` |  | [documents.services](documents.services.md) | 24 |
| `collect(actor)` | [(key, title, short title, rows)], only what has something. | [core.views](core.views.md) | 34 |
| `attention(request)` |  |  | 65 |

Only used inside: `_is_mine`, `_add_sources`.


## Connections

- **Uses:** [core.models](core.models.md), [inventory.alerts](inventory.alerts.md), [inventory.models](inventory.models.md)
- **Used by:** [core.views](core.views.md), [documents.services](documents.services.md)
- **Tests that touch it:** [tests.test_attention](tests.test_attention.md)
