---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.own_loans

What belongs to somebody is with them, unless it has a place or somebody else has it.

Before, people took their own things and put them back like those of the company. Used by the migration, and
when an older backup is restored.

File: `src/inventory/own_loans.py`, 15 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `end_own_loans(loans)` | Close the open entries that say that somebody has their own thing. `loans` is the model. | [core.archives](core.archives.md) | 10 |


## Connections

- **Uses:** nothing else in the project
- **Used by:** [core.archives](core.archives.md)
- **Tests that touch it:** [tests.test_who_has_what](tests.test_who_has_what.md)
