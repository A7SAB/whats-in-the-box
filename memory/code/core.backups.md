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

File: `src/core/backups.py`, 260 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class BackupError(Exception)` | A message that is safe to show to an administrator. | [core.management.commands.ctl](core.management.commands.ctl.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md) | 35 |
| `root()` |  | [core.management.commands.ctl](core.management.commands.ctl.md) | 39 |
| `list_backups()` | Finished backups on disk, newest first. | [core.health](core.health.md), [core.management.commands.ctl](core.management.commands.ctl.md), [core.views](core.views.md) | 45 |
| `find_backup(name)` |  | [core.management.commands.ctl](core.management.commands.ctl.md), [core.views](core.views.md) | 56 |
| `run_job(job, actor)` | Carry out one BackupJob and record how it went. | [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md) | 137 |
| `create_backup(actor, trigger)` |  | [core.management.commands.ctl](core.management.commands.ctl.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md) | 157 |
| `request_backup(actor)` | Queue a backup for the scheduler. The web container never needs write access to backups. | [core.views](core.views.md) | 162 |
| `apply_retention()` |  |  | 174 |
| `verify(path)` |  | [core.management.commands.ctl](core.management.commands.ctl.md) | 206 |
| `restore(actor, path)` | Replace the database and attachments with a backup. | [core.management.commands.ctl](core.management.commands.ctl.md) | 213 |

Only used inside: `_run`, `_sha256`, `_exclusive`, `_write_archive`, `_unpack`, `_has_tables`.


## Connections

- **Uses:** [audit.log](audit.log.md), [core.models](core.models.md)
- **Used by:** [core.health](core.health.md), [core.management.commands.ctl](core.management.commands.ctl.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [core.views](core.views.md)
- **Tests that touch it:** [tests.test_access](tests.test_access.md), [tests.test_system](tests.test_system.md)
