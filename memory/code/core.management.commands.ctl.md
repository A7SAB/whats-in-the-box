---
generated: true
kind: module
app: core
tags: [code/module]
---

# core.management.commands.ctl

The administrative command line, normally started through ./inventoryctl.

It is a thin layer: every change goes through the same service functions as the
browser, so validation, permissions and the audit log are identical.
Passwords are typed at a prompt or read from standard input, never taken as an
argument, because arguments show up in process lists and shell history.

File: `src/core/management/commands/ctl.py`, 572 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `describe(exc)` |  |  | 34 |
| `class Command(BaseCommand)` |  |  | 41 |


## Connections

- **Uses:** [accounts.backends](accounts.backends.md), [accounts.capabilities](accounts.capabilities.md), [accounts.models](accounts.models.md), [accounts.services](accounts.services.md), [audit.log](audit.log.md), [core.actor](core.actor.md), [core.archives](core.archives.md), [core.backups](core.backups.md), [core.health](core.health.md), [core.models](core.models.md), [inventory.csv_io](inventory.csv_io.md), [inventory.models](inventory.models.md), [inventory.search](inventory.search.md), [inventory.services](inventory.services.md)
