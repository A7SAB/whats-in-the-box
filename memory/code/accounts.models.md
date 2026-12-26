---
generated: true
kind: module
app: accounts
tags: [code/module]
---

# accounts.models

No description in the file. 7 functions and classes.

File: `src/accounts/models.py`, 161 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| [class Capability](Table%20Capability.md) |  | [accounts.capabilities](accounts.capabilities.md), [accounts.services](accounts.services.md), [core.archives](core.archives.md) | 13 |
| [class Role](Table%20Role.md) |  | [accounts.capabilities](accounts.capabilities.md), [accounts.forms](accounts.forms.md), [accounts.services](accounts.services.md), [accounts.views](accounts.views.md), [core.archives](core.archives.md), [core.management.commands.ctl](core.management.commands.ctl.md) | 26 |
| `class UserManager(BaseUserManager)` |  |  | 50 |
| [class User](Table%20User.md) |  | [accounts.backends](accounts.backends.md), [accounts.services](accounts.services.md), [accounts.twofactor](accounts.twofactor.md), [accounts.views](accounts.views.md), [audit.views](audit.views.md), [core.archives](core.archives.md), [core.backups](core.backups.md), [core.forms](core.forms.md), [core.management.commands.ctl](core.management.commands.ctl.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [core.views](core.views.md), [inventory.csv_io](inventory.csv_io.md), [inventory.forms](inventory.forms.md) | 55 |
| [class RecoveryCode](Table%20RecoveryCode.md) |  | [accounts.twofactor](accounts.twofactor.md), [core.archives](core.archives.md) | 117 |
| [class Device](Table%20Device.md) | A phone or computer that stays signed in. | [accounts.devices](accounts.devices.md), [accounts.views](accounts.views.md) | 129 |
| [class LoginThrottle](Table%20LoginThrottle.md) | Attempt counters, kept in the database so all workers share them. | [accounts.throttle](accounts.throttle.md) | 152 |


## Connections

- **Uses:** [accounts.capabilities](accounts.capabilities.md), [core.appearance](core.appearance.md)
- **Used by:** [accounts.backends](accounts.backends.md), [accounts.capabilities](accounts.capabilities.md), [accounts.devices](accounts.devices.md), [accounts.forms](accounts.forms.md), [accounts.services](accounts.services.md), [accounts.throttle](accounts.throttle.md), [accounts.twofactor](accounts.twofactor.md), [accounts.views](accounts.views.md), [audit.views](audit.views.md), [core.archives](core.archives.md), [core.backups](core.backups.md), [core.forms](core.forms.md), [core.management.commands.ctl](core.management.commands.ctl.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [core.views](core.views.md), [inventory.csv_io](inventory.csv_io.md), [inventory.forms](inventory.forms.md)
- **Tests that touch it:** [tests.helpers](tests.helpers.md), [tests.test_access](tests.test_access.md), [tests.test_admin_pages](tests.test_admin_pages.md), [tests.test_archives](tests.test_archives.md), [tests.test_auth](tests.test_auth.md), [tests.test_details](tests.test_details.md), [tests.test_labels_in_public](tests.test_labels_in_public.md), [tests.test_locations_together](tests.test_locations_together.md), [tests.test_setup_pages](tests.test_setup_pages.md), [tests.test_setups](tests.test_setups.md), [tests.test_system](tests.test_system.md), [tests.test_upgrade](tests.test_upgrade.md), [tests.test_who_has_what](tests.test_who_has_what.md)
