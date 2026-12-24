---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.csv_io

CSV import and export.

File: `src/inventory/csv_io.py`, 375 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class ImportFailed(ValidationError)` | Carries every problem found, each with its row number. |  | 32 |
| `export_csv(actor, stream, items=None, empty=None)` | One row per piece or counted amount and location, in the same layout the import reads. | [core.archives](core.archives.md), [core.management.commands.ctl](core.management.commands.ctl.md), [inventory.views](inventory.views.md) | 47 |
| `read_text(data)` |  | [core.management.commands.ctl](core.management.commands.ctl.md), [inventory.forms](inventory.forms.md) | 83 |
| `import_csv(actor, text, *, dry_run=False, create_missing=False)` | Import everything or nothing. | [core.management.commands.ctl](core.management.commands.ctl.md), [inventory.views](inventory.views.md) | 94 |

Only used inside: `_guard`, `_unguard`, `_messages`, `_parse`, `_Lookup`, `_whole_number`, `_extra`, `_find_model`, `_find_item`, `_owner`, `_import_row`, `_is_older`, `_taken`.


## Connections

- **Uses:** [accounts.models](accounts.models.md), [audit.log](audit.log.md), [inventory.models](inventory.models.md), [inventory.services](inventory.services.md)
- **Used by:** [core.archives](core.archives.md), [core.management.commands.ctl](core.management.commands.ctl.md), [inventory.forms](inventory.forms.md), [inventory.views](inventory.views.md)
- **Tests that touch it:** [tests.test_inventory](tests.test_inventory.md), [tests.test_models_and_loans](tests.test_models_and_loans.md), [tests.test_places_and_address](tests.test_places_and_address.md), [tests.test_upgrade](tests.test_upgrade.md), [tests.test_who_has_what](tests.test_who_has_what.md)
