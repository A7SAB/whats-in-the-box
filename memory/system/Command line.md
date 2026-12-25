---
kind: system
tags: [system]
---

# Command line

`./inventoryctl` runs [core.management.commands.ctl](../code/core.management.commands.ctl.md) in the scheduler container. All commands are in [the guide](../../wiki/reference/command-line.md).

- It uses the same services as the browser, and is in the [Audit log](../topics/Audit%20log.md) as “Command line”.
- It may do everything: whoever has a shell on the server already has the database.
- A password is typed or piped in, never an argument, because arguments show up in process lists.
- `restore` and its two smaller versions stop the website first.
- `health` ends with an error code when something is broken, for a monitoring tool. Code: [core.health](../code/core.health.md).
