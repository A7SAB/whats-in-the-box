---
generated: true
kind: module
app: accounts
tags: [code/module]
---

# accounts.services

Rules for users, roles and permissions, shared by the browser and the CLI.

File: `src/accounts/services.py`, 229 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `create_user(actor, *, username, role, password, full_name='', email='', extra=(), must_change_password=True)` |  | [accounts.views](accounts.views.md), [core.management.commands.ctl](core.management.commands.ctl.md) | 48 |
| `update_user(actor, user, *, extra=None, **values)` |  | [accounts.views](accounts.views.md), [core.management.commands.ctl](core.management.commands.ctl.md) | 71 |
| `set_active(actor, user, active)` |  | [accounts.views](accounts.views.md), [core.management.commands.ctl](core.management.commands.ctl.md) | 109 |
| `reset_password(actor, user, password, must_change=True)` |  | [accounts.views](accounts.views.md), [core.management.commands.ctl](core.management.commands.ctl.md) | 128 |
| `change_own_password(actor, password)` |  | [accounts.views](accounts.views.md) | 145 |
| `reset_two_factor(actor, user)` |  | [accounts.views](accounts.views.md), [core.management.commands.ctl](core.management.commands.ctl.md) | 156 |
| `end_sessions(user)` | Changing the password already invalidates sessions; this also removes the rows. |  | 164 |
| `remove_device(actor, device)` | People remove their own devices; user managers can remove anyone's, such as a lost phone. | [accounts.views](accounts.views.md) | 173 |
| `save_role(actor, *, role=None, name, description='', capabilities=())` |  | [accounts.views](accounts.views.md) | 189 |
| `delete_role(actor, role)` |  | [accounts.views](accounts.views.md) | 220 |

Only used inside: `_codes`, `_within_reach`, `_lock_administrators`, `_ensure_administrator_remains`, `_get`.


## Connections

- **Uses:** [accounts.capabilities](accounts.capabilities.md), [accounts.models](accounts.models.md), [accounts.twofactor](accounts.twofactor.md), [audit.log](audit.log.md)
- **Used by:** [accounts.views](accounts.views.md), [core.management.commands.ctl](core.management.commands.ctl.md)
- **Tests that touch it:** [tests.helpers](tests.helpers.md), [tests.test_access](tests.test_access.md), [tests.test_archives](tests.test_archives.md), [tests.test_auth](tests.test_auth.md), [tests.test_system](tests.test_system.md), [tests.test_who_has_what](tests.test_who_has_what.md)
