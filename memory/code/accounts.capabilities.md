---
generated: true
kind: module
app: accounts
tags: [code/module]
---

# accounts.capabilities

The complete list of things a person can be allowed to do.

Viewing and searching the inventory needs no capability: every active account
can do that. Everything else is listed here, checked in the service layer, and
grantable through a role or directly to one person.

File: `src/accounts/capabilities.py`, 62 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `sync_capabilities(**kwargs)` | Runs after every migration, so upgrades can introduce capabilities. |  | 47 |


## Connections

- **Uses:** [accounts.models](accounts.models.md)
- **Used by:** [accounts.forms](accounts.forms.md), [accounts.models](accounts.models.md), [accounts.services](accounts.services.md), [accounts.views](accounts.views.md), [core.actor](core.actor.md), [core.archives](core.archives.md), [core.management.commands.ctl](core.management.commands.ctl.md)
- **Tests that touch it:** [tests.test_access](tests.test_access.md)
