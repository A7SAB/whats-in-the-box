---
generated: true
kind: module
app: core
tags: [code/module]
---

# core.backups

Backing up and restoring the database together with uploaded files.

A backup is one .tar file holding a PostgreSQL dump, every attachment and a
manifest with checksums. A .sha256 file sits beside it so offline copies can be
checked with standard tools.

File: `src/core/backups.py`, 414 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class BackupError(Exception)` | A message that is safe to show to an administrator. | [core.management.commands.ctl](core.management.commands.ctl.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [core.views](core.views.md) | 41 |
| `root()` |  | [core.management.commands.ctl](core.management.commands.ctl.md) | 45 |
| `list_backups()` | Finished backups on disk, newest first. | [core.health](core.health.md), [core.management.commands.ctl](core.management.commands.ctl.md), [core.views](core.views.md) | 51 |
| `find_backup(name)` |  | [core.management.commands.ctl](core.management.commands.ctl.md), [core.views](core.views.md) | 62 |
| `run_job(job, actor)` | Carry out one BackupJob and record how it went. | [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md) | 143 |
| `create_backup(actor, trigger)` |  | [core.management.commands.ctl](core.management.commands.ctl.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md) | 163 |
| `request_backup(actor)` | Queue a backup for the scheduler. The web container never needs write access to backups. | [core.views](core.views.md) | 168 |
| `apply_retention()` |  |  | 180 |
| `verify(path)` |  | [core.management.commands.ctl](core.management.commands.ctl.md) | 220 |
| `inspect(path, folder, username)` | Check an uploaded backup completely, without changing anything, and say what is in it. | [core.views](core.views.md) | 245 |
| `closed()` | Keep people out of the website meanwhile. What they enter would be lost. | [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md) | 281 |
| `is_closed()` |  | [core.middleware](core.middleware.md) | 292 |
| `reopen()` | After a restart in the middle of a restore: finish the last step, and let people in again. | [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md) | 299 |
| `restore(actor, path, uploaded_as=None)` | Replace the database and attachments with a backup. | [core.management.commands.ctl](core.management.commands.ctl.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md) | 359 |

Only used inside: `_run`, `_sha256`, `_exclusive`, `_write_archive`, `_unpack`, `_check_version`, `_rows`, `_notice`, `_replace_database`, `_attachments`, `_copy_files`, `_keep_only`, `_put_back`, `_after_restore`, `_has_tables`.


## Connections

- **Uses:** [accounts.models](accounts.models.md), [audit.log](audit.log.md), [core.models](core.models.md), [documents.models](documents.models.md)
- **Used by:** [core.health](core.health.md), [core.management.commands.ctl](core.management.commands.ctl.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [core.middleware](core.middleware.md), [core.views](core.views.md)
- **Tests that touch it:** [tests.test_access](tests.test_access.md), [tests.test_system](tests.test_system.md)
