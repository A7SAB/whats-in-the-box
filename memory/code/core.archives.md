---
generated: true
kind: module
app: core
tags: [code/module]
---

# core.archives

Two partial backups, next to the complete one in core.backups.

* The inventory archive is a .zip with every category, group, location, model,
  piece, loan, picture and file, plus inventory.csv for reading in a spreadsheet.
* The configuration archive holds settings, roles and users. It contains
  password hashes and two-step secrets, so it is always encrypted.

Restoring either replaces that part and leaves the other, and the audit log, alone.

File: `src/core/archives.py`, 447 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class ExactEncoder(DjangoJSONEncoder)` | Django's own encoder rounds times to milliseconds; a backup shouldn't. |  | 91 |
| `class ArchiveError(ValidationError)` | Something is wrong with an archive. The message is safe to show. | [core.views](core.views.md) | 98 |
| `incoming()` | Working folder shared by the web and scheduler containers. | [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [core.views](core.views.md) | 102 |
| `export_inventory(actor)` | Write the archive to a temporary file and return its path. The caller deletes it. | [core.management.commands.ctl](core.management.commands.ctl.md), [core.views](core.views.md) | 131 |
| `read_inventory(path)` | Check an archive completely, without changing anything. Returns (manifest, rows). | [core.management.commands.ctl](core.management.commands.ctl.md), [core.views](core.views.md) | 188 |
| `describe_inventory(manifest)` |  | [core.management.commands.ctl](core.management.commands.ctl.md), [core.views](core.views.md) | 220 |
| `restore_inventory(actor, path)` | Replace the whole inventory. Numbers stay the same, so printed labels keep working. | [core.management.commands.ctl](core.management.commands.ctl.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md) | 227 |
| `export_config(actor, passphrase)` | The encrypted configuration, as bytes. | [core.management.commands.ctl](core.management.commands.ctl.md), [core.views](core.views.md) | 332 |
| `read_config(data, passphrase)` |  | [core.management.commands.ctl](core.management.commands.ctl.md), [core.views](core.views.md) | 367 |
| `describe_config(content)` |  | [core.management.commands.ctl](core.management.commands.ctl.md), [core.views](core.views.md) | 382 |
| `restore_config(actor, content)` | Replace settings, roles and users. | [core.management.commands.ctl](core.management.commands.ctl.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md) | 388 |

Only used inside: `_known_migrations`, `_manifest`, `_check_manifest`, `_user_fields`, `_pictures`, `_write_inventory`, `_many`, `_upgrade`, `_replace_rows`, `_reset_numbering`, `_key`, `_setting_names`, `_require_full_control`.


## Connections

- **Uses:** [accounts.capabilities](accounts.capabilities.md), [accounts.models](accounts.models.md), [accounts.twofactor](accounts.twofactor.md), [audit.log](audit.log.md), [audit.models](audit.models.md), [core.models](core.models.md), [inventory.always_asked](inventory.always_asked.md), [inventory.csv_io](inventory.csv_io.md), [inventory.models](inventory.models.md), [inventory.own_choices](inventory.own_choices.md), [inventory.own_loans](inventory.own_loans.md), [inventory.ready_templates](inventory.ready_templates.md), [inventory.upgrade_to_1_4](inventory.upgrade_to_1_4.md), [inventory.upgrade_to_1_7](inventory.upgrade_to_1_7.md)
- **Used by:** [core.management.commands.ctl](core.management.commands.ctl.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [core.views](core.views.md)
- **Tests that touch it:** [tests.test_archives](tests.test_archives.md), [tests.test_data_in_and_out](tests.test_data_in_and_out.md), [tests.test_details](tests.test_details.md), [tests.test_packs](tests.test_packs.md), [tests.test_system](tests.test_system.md), [tests.test_upgrade](tests.test_upgrade.md)
