---
kind: topic
tags: [topic/people]
---

# Roles and permissions

Anybody who can sign in may look and search. Everything else is a permission from the [list of capabilities](../code/Capabilities.md), through a role or directly for one person.

| Role | In short |
| --- | --- |
| View Only | Looks |
| Standard User | Runs the whole inventory, also deleting. Not accounts, settings, backups, the audit log, templates, or the names of who has what |
| Inventory Manager | The same, and sees names, changes owners, manages templates, reads the audit log |
| Administrator | Everything |

- **Checked twice**: by `@needs` on the view, and by `actor.require` in the service. Forgetting the first can't open a hole.
- Nobody can give, or take over an account with, more than they have themselves (`_within_reach`).
- Nobody changes their own role, and the last active administrator can't be removed.
- Accounts are never deleted, only deactivated, because the [Audit log](Audit%20log.md) refers to them.
- `sync_capabilities` runs after every migration. It fills built-in roles only when they are new, so a new permission needs a migration for existing installations. See [How to change things](../how-to/How%20to%20change%20things.md).
- Roles can be changed and added in the browser. The administrator role is fixed.

Code: [accounts.capabilities](../code/accounts.capabilities.md), [accounts.services](../code/accounts.services.md). Tables: [Table User](../code/Table%20User.md), [Table Role](../code/Table%20Role.md), [Table Capability](../code/Table%20Capability.md). Tests: [tests.test_access](../code/tests.test_access.md) tries every [address](../code/Addresses.md) as every role.
