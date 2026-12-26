---
generated: true
kind: module
app: core
tags: [code/module]
---

# core.actor

Who is doing something, and from where.

Every service function takes an Actor. That gives the web interface and the
command line one shared path through permission checks and audit logging.

File: `src/core/actor.py`, 56 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class PasswordNeeded(PermissionDenied)` | The person may do this, but this device was remembered: ask for the password first. | [accounts.views](accounts.views.md), [core.middleware](core.middleware.md) | 14 |
| `class Actor` |  | [accounts.devices](accounts.devices.md), [accounts.middleware](accounts.middleware.md), [accounts.views](accounts.views.md), [core.management.commands.ctl](core.management.commands.ctl.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [core.middleware](core.middleware.md), [documents.management.commands.run_mailer](documents.management.commands.run_mailer.md) | 19 |


## Connections

- **Uses:** [accounts.capabilities](accounts.capabilities.md)
- **Used by:** [accounts.devices](accounts.devices.md), [accounts.middleware](accounts.middleware.md), [accounts.views](accounts.views.md), [core.management.commands.ctl](core.management.commands.ctl.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [core.middleware](core.middleware.md), [documents.management.commands.run_mailer](documents.management.commands.run_mailer.md)
- **Tests that touch it:** [tests.helpers](tests.helpers.md), [tests.test_access](tests.test_access.md), [tests.test_archives](tests.test_archives.md), [tests.test_attention](tests.test_attention.md), [tests.test_data_in_and_out](tests.test_data_in_and_out.md), [tests.test_documents](tests.test_documents.md), [tests.test_inventory](tests.test_inventory.md), [tests.test_locations_together](tests.test_locations_together.md), [tests.test_models_and_loans](tests.test_models_and_loans.md), [tests.test_packs](tests.test_packs.md), [tests.test_setup_pages](tests.test_setup_pages.md), [tests.test_setups](tests.test_setups.md), [tests.test_who_has_what](tests.test_who_has_what.md)
