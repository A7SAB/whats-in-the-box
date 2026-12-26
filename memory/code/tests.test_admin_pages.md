---
generated: true
kind: test
app: tests
tags: [code/test]
---

# tests.test_admin_pages

Administration in the browser, start to finish.

File: `src/tests/test_admin_pages.py`, 128 lines.

## AdministrationPages



- every page opens
- user from start to finish
- role from start to finish
- groups and locations
- import and stock buttons
- labels for ticked places ask when nothing is ticked
- saving no serial numbers says so
- removed rows are left out
- backup request and download

## Connections

- **Uses:** [accounts.models](accounts.models.md), [audit.models](audit.models.md), [core.models](core.models.md), [inventory.models](inventory.models.md), [tests.helpers](tests.helpers.md)
