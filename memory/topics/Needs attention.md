---
kind: topic
tags: [topic/inventory]
---

# Needs attention

One page with what somebody should do something about, and its number on the dashboard. [inventory.alerts](../code/inventory.alerts.md) finds it and changes nothing; [inventory.attention](../code/inventory.attention.md) shows it.

| Part | When |
| --- | --- |
| We don't have this | It ran out. Something that is all in use did not |
| Buy | At or below its number everywhere together, or a label that means “low” |
| Refill | One place is low, and there is more somewhere else |
| Can't be used now | Its condition label stops taking |
| Dates | A batch or a date attribute comes near or has passed |
| Not checked for a long time | Longer ago than `check_days` |

- The shopping list has the first two, as PDF or CSV, for who may export. Prices and ordering are left out on purpose.
- What a label says doesn't count, such as “Used”, is left out of the number for the alert.
- [Personal things](Personal%20things.md) are only there for their owner and for inventory managers.
- A model that nothing was ever added to is never low. The catalogue hides it too, with the filter “Never added” to see it (`find_models(with_new=True)`).

See [Stock](Stock.md), [Settings of a model](Settings%20of%20a%20model.md). Tests: [tests.test_attention](../code/tests.test_attention.md).
