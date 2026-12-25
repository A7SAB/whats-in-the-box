---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.ready_templates

The templates a new installation starts with. They are ordinary templates: people can change or delete them.

File: `src/inventory/ready_templates.py`, 55 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `add_ready(Attribute, Template)` | Add those that aren't there. A migration gives its own version of the two tables. | [core.archives](core.archives.md) | 47 |

Only used inside: `_condition`, `_attribute`, `_setup`.


## Connections

- **Uses:** nothing else in the project
- **Used by:** [core.archives](core.archives.md)
- **Tests that touch it:** [tests.test_data_in_and_out](tests.test_data_in_and_out.md), [tests.test_setups](tests.test_setups.md)
