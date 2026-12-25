---
generated: true
kind: module
app: core
tags: [code/module]
---

# core.models

No description in the file. 4 functions and classes.

File: `src/core/models.py`, 145 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `logo_path(instance, filename)` |  |  | 10 |
| [class SiteSettings](Table%20SiteSettings.md) | The one row of settings that administrators can change in the browser. | [accounts.devices](accounts.devices.md), [accounts.middleware](accounts.middleware.md), [accounts.views](accounts.views.md), [core.address](core.address.md), [core.archives](core.archives.md), [core.backups](core.backups.md), [core.context](core.context.md), [core.forms](core.forms.md), [core.health](core.health.md), [core.management.commands.ctl](core.management.commands.ctl.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [core.views](core.views.md), [documents.services](documents.services.md), [documents.views](documents.views.md), [inventory.adding](inventory.adding.md), [inventory.attention](inventory.attention.md), [inventory.scan](inventory.scan.md), [inventory.services](inventory.services.md), [inventory.views](inventory.views.md) | 14 |
| [class BackupJob](Table%20BackupJob.md) | One backup run. The files on disk remain the source of truth. | [core.backups](core.backups.md), [core.management.commands.ctl](core.management.commands.ctl.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [core.views](core.views.md) | 82 |
| [class RestoreJob](Table%20RestoreJob.md) | A backup that someone uploaded, checked and perhaps confirmed. | [core.backups](core.backups.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [core.views](core.views.md) | 114 |


## Connections

- **Uses:** [core.appearance](core.appearance.md)
- **Used by:** [accounts.devices](accounts.devices.md), [accounts.middleware](accounts.middleware.md), [accounts.views](accounts.views.md), [core.address](core.address.md), [core.archives](core.archives.md), [core.backups](core.backups.md), [core.context](core.context.md), [core.forms](core.forms.md), [core.health](core.health.md), [core.management.commands.ctl](core.management.commands.ctl.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [core.views](core.views.md), [documents.services](documents.services.md), [documents.views](documents.views.md), [inventory.adding](inventory.adding.md), [inventory.attention](inventory.attention.md), [inventory.scan](inventory.scan.md), [inventory.services](inventory.services.md), [inventory.views](inventory.views.md)
- **Tests that touch it:** [tests.test_access](tests.test_access.md), [tests.test_admin_pages](tests.test_admin_pages.md), [tests.test_archives](tests.test_archives.md), [tests.test_attention](tests.test_attention.md), [tests.test_auth](tests.test_auth.md), [tests.test_documents](tests.test_documents.md), [tests.test_labels_in_public](tests.test_labels_in_public.md), [tests.test_places_and_address](tests.test_places_and_address.md), [tests.test_system](tests.test_system.md), [tests.test_upgrade](tests.test_upgrade.md)
