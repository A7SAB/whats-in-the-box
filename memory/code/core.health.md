---
generated: true
kind: module
app: core
tags: [code/module]
---

# core.health

Checks used by `inventoryctl health`.

File: `src/core/health.py`, 50 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `check()` | A list of (name, "ok" / "warning" / "error", detail). | [core.management.commands.ctl](core.management.commands.ctl.md) | 15 |


## Connections

- **Uses:** [core.backups](core.backups.md), [core.models](core.models.md)
- **Used by:** [core.management.commands.ctl](core.management.commands.ctl.md)
