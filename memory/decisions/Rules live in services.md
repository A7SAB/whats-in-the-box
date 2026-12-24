---
kind: decision
tags: [decision]
---

# Rules live in services

**Decision:** views, the command line and the CSV import only collect input. All rules are in `services.py`.

**Why:** there are several ways in. With the rules in one place, permission, checks and the log are the same everywhere, and a forgotten check in a view opens nothing.

**Watch:** never write to the tables from a view. The [upgrade](../project/Upgrade%20from%201.3%20to%201.4.md) is the exception: it works on plain rows, because the services will change.

See [Services and the Actor](../system/Services%20and%20the%20Actor.md).
