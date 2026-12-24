---
kind: system
tags: [system]
---

# Services and the Actor

Every change goes through a function in a `services.py`, with an `Actor` first: who does it, from where, and is it a [remembered phone](../topics/Remembered%20phones.md).

A service does the same steps every time, in one transaction:

1. `actor.require("items.edit")`: at least one of the named [permissions](../code/Capabilities.md).
2. Lock the rows, the item before its loan, so two people can't wait for each other.
3. Check everything, and raise a `ValidationError` in words that people understand.
4. Change the data.
5. `record(...)` in the [Audit log](../topics/Audit%20log.md).

- `Actor.web`, `Actor.cli` and `Actor.system` are the three kinds. The last two may do everything.
- `PermissionDenied` means they may not. `PasswordNeeded` means they may, after typing the password.
- `needs`, `attempt` and `apply_errors` in [core.web](../code/core.web.md) are the short ways for a view.
- Service functions that begin with `_` don't check permissions. They are for use inside.

The services: [inventory.services](../code/inventory.services.md), [accounts.services](../code/accounts.services.md), [documents.services](../code/documents.services.md), and [inventory.packs](../code/inventory.packs.md), [core.backups](../code/core.backups.md) and [core.archives](../code/core.archives.md) in the same style. Code: [core.actor](../code/core.actor.md). Why: [Rules live in services](../decisions/Rules%20live%20in%20services.md).
