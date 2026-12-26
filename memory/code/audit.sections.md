---
generated: true
kind: module
app: audit
tags: [code/module]
---

# audit.sections

The parts of the audit log: which kind each action is, and which kinds stand together.

File: `src/audit/sections.py`, 37 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `kind_of(action)` |  |  | 27 |
| `section_of(action)` | The section of an action, or nothing for one that this version doesn't know. | [audit.models](audit.models.md), [audit.views](audit.views.md) | 31 |
| `actions_in(section='', kind='')` |  | [audit.views](audit.views.md) | 36 |


## Connections

- **Uses:** [audit.log](audit.log.md)
- **Used by:** [audit.models](audit.models.md), [audit.views](audit.views.md)
- **Tests that touch it:** [tests.test_inventory](tests.test_inventory.md)
