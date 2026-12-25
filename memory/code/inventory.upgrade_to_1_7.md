---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.upgrade_to_1_7

Turning models that nobody ever had into templates.

Until 1.7 a list to choose from was made of models without a single record. Those are templates now.
Used by migration 0018 and when an inventory backup from before 1.7 is restored, so both give the same
result. Like the step to 1.4 it works on plain rows, as Django's serializers write them, and never looks
at the current models. Don't change it when those change; add a next step instead.

A model with a record keeps everything: also one that is archived, lent, personal or at zero. So does a
model that had pieces once, which its next number tells. Nothing is thrown away: the details are in the
template, and all of them, with the usual place, are in the audit log.

File: `src/inventory/upgrade_to_1_7.py`, 88 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `upgrade(rows)` | Returns (new rows, notes for the audit log, {number of a model that is gone: its name}). | [core.archives](core.archives.md) | 27 |
| `mend_filter(query, gone)` | A saved filter for a model that is gone looks for its name, so it finds the model once that is there again. | [core.archives](core.archives.md) | 82 |

Only used inside: `_setup`, `_names`, `_fit`.


## Connections

- **Uses:** nothing else in the project
- **Used by:** [core.archives](core.archives.md)
- **Tests that touch it:** [tests.test_data_in_and_out](tests.test_data_in_and_out.md)
