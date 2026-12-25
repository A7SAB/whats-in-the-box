---
generated: true
kind: module
app: core
tags: [code/module]
---

# core.management.commands.run_scheduler

A small loop that runs backups and housekeeping. Runs in its own container.

File: `src/core/management/commands/run_scheduler.py`, 159 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `backup_due(site, now)` | True once per day after the chosen hour. A failed run is retried after 30 minutes. |  | 29 |
| `tick(now=None)` |  |  | 42 |
| `restore_part(job)` | Restore an uploaded inventory or configuration, after saving everything as it is now. |  | 57 |
| `restore_everything(job)` | Restore an uploaded full backup. It also replaces the table that this job is in. |  | 83 |
| `tidy_restores()` | Forget uploads nobody confirmed, and files left behind by an interruption. |  | 107 |
| `class Command(BaseCommand)` |  |  | 126 |

Only used inside: `_attempt`.


## Connections

- **Uses:** [accounts.models](accounts.models.md), [accounts.throttle](accounts.throttle.md), [accounts.twofactor](accounts.twofactor.md), [audit.log](audit.log.md), [core.actor](core.actor.md), [core.archives](core.archives.md), [core.backups](core.backups.md), [core.models](core.models.md), [documents.services](documents.services.md)
- **Tests that touch it:** [tests.test_system](tests.test_system.md)
