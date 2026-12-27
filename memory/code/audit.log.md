---
generated: true
kind: module
app: audit
tags: [code/module]
---

# audit.log

Writing to the audit log.

File: `src/audit/log.py`, 145 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `record(actor, action, obj=None, changes=None, note='')` | Append one event. Call inside the same transaction as the change itself. | [accounts.devices](accounts.devices.md), [accounts.middleware](accounts.middleware.md), [accounts.services](accounts.services.md), [accounts.twofactor](accounts.twofactor.md), [accounts.views](accounts.views.md), [core.archives](core.archives.md), [core.backups](core.backups.md), [core.management.commands.ctl](core.management.commands.ctl.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [core.views](core.views.md), [documents.management.commands.run_mailer](documents.management.commands.run_mailer.md), [documents.services](documents.services.md), [inventory.arranging](inventory.arranging.md), [inventory.csv_io](inventory.csv_io.md), [inventory.packs](inventory.packs.md), [inventory.services](inventory.services.md), [inventory.setups](inventory.setups.md) | 118 |
| `plain(value)` |  |  | 131 |
| `snapshot(obj, fields)` |  | [accounts.services](accounts.services.md), [core.views](core.views.md), [inventory.services](inventory.services.md) | 139 |
| `diff(before, after)` |  | [accounts.services](accounts.services.md), [core.views](core.views.md), [inventory.arranging](inventory.arranging.md), [inventory.services](inventory.services.md), [inventory.setups](inventory.setups.md) | 143 |

Only used inside: `_short`.


## Connections

- **Uses:** [audit.models](audit.models.md)
- **Used by:** [accounts.devices](accounts.devices.md), [accounts.middleware](accounts.middleware.md), [accounts.services](accounts.services.md), [accounts.twofactor](accounts.twofactor.md), [accounts.views](accounts.views.md), [audit.models](audit.models.md), [audit.sections](audit.sections.md), [core.archives](core.archives.md), [core.backups](core.backups.md), [core.management.commands.ctl](core.management.commands.ctl.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [core.views](core.views.md), [documents.management.commands.run_mailer](documents.management.commands.run_mailer.md), [documents.services](documents.services.md), [inventory.arranging](inventory.arranging.md), [inventory.csv_io](inventory.csv_io.md), [inventory.packs](inventory.packs.md), [inventory.services](inventory.services.md), [inventory.setups](inventory.setups.md)
- **Tests that touch it:** [tests.test_inventory](tests.test_inventory.md)
