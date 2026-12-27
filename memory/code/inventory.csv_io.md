---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.csv_io

CSV import and export.

File: `src/inventory/csv_io.py`, 621 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class ImportFailed(ValidationError)` | Carries every problem found, each with its row number. |  | 42 |
| `export_csv(actor, stream, items=None, empty=None)` | One row per piece or counted amount and location, in the same layout the import reads. | [core.archives](core.archives.md), [core.management.commands.ctl](core.management.commands.ctl.md), [inventory.views](inventory.views.md) | 76 |
| `describe_version(product, variant)` | “Color: Green \| Size: M” |  | 118 |
| `read_text(data)` |  | [core.management.commands.ctl](core.management.commands.ctl.md), [inventory.forms](inventory.forms.md) | 124 |
| `import_csv(actor, text, *, dry_run=False, create_missing=False)` | Import everything or nothing. | [core.management.commands.ctl](core.management.commands.ctl.md), [inventory.views](inventory.views.md) | 135 |
| `find_version(actor, product, text, may_create=True)` | The version that “Color: Green”, or only “Green”, means. Also for the command line. | [core.management.commands.ctl](core.management.commands.ctl.md) | 400 |

Only used inside: `_guard`, `_unguard`, `_join`, `_split`, `_labelled`, `_messages`, `_parse`, `_Lookup`, `_whole_number`, `_extra`, `_pairs`, `_attribute_row`, `_new_model`, `_settle_model`, `_has_batch`, `_condition`, `_date`, `_kind`, `_same_kind`, `_find_model`, `_is_template`, `_find_item`, `_owner`, `_import_row`, `_by_label`, `_is_older`, `_taken`.


## Connections

- **Uses:** [accounts.models](accounts.models.md), [audit.log](audit.log.md), [inventory.models](inventory.models.md), [inventory.services](inventory.services.md), [inventory.setups](inventory.setups.md)
- **Used by:** [core.archives](core.archives.md), [core.management.commands.ctl](core.management.commands.ctl.md), [documents.services](documents.services.md), [inventory.forms](inventory.forms.md), [inventory.views](inventory.views.md)
- **Tests that touch it:** [tests.test_data_in_and_out](tests.test_data_in_and_out.md), [tests.test_details](tests.test_details.md), [tests.test_inventory](tests.test_inventory.md), [tests.test_limits](tests.test_limits.md), [tests.test_models_and_loans](tests.test_models_and_loans.md), [tests.test_places_and_address](tests.test_places_and_address.md), [tests.test_upgrade](tests.test_upgrade.md), [tests.test_who_has_what](tests.test_who_has_what.md)
