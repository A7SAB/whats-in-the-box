---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.upgrade_to_1_4

Turning a 1.2 or 1.3 inventory into models and pieces.

Used by migration 0010 and when an older inventory backup is restored, so both
give the same result. It works on plain rows, as Django's serializers write them:
{"model": "inventory.item", "pk": 12, "fields": {...}}. It never looks at the
current models. Don't change it when those change; add a next step instead.

Items keep their number, and with it their stock, loans, files, history and
printed labels. Nothing is added up and nothing is thrown away.

File: `src/inventory/upgrade_to_1_4.py`, 213 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `is_old(rows)` | Whether these rows come from before 1.4. | [core.archives](core.archives.md) | 20 |
| `upgrade(rows, unasked=frozenset())` | Returns (new rows, notes for the audit log). | [core.archives](core.archives.md) | 47 |

Only used inside: `_text`, `_Type`, `_groups`, `_categories`, `_commonest`, `_products`.


## Connections

- **Uses:** nothing else in the project
- **Used by:** [core.archives](core.archives.md)
- **Tests that touch it:** [tests.test_upgrade](tests.test_upgrade.md)
