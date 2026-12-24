---
generated: true
kind: test
app: tests
tags: [code/test]
---

# tests.test_upgrade

Inventories from version 1.2 and 1.3: the update itself, their backups and their spreadsheets.

The fixtures were made by those versions, with invented contents.

File: `src/tests/test_upgrade.py`, 147 lines.

## TheUpgrade

On plain rows. The migration and the restore of an old backup both use this.

- nothing is lost or added
- running it twice gives the same
- pieces are not invented
- numbers are unique within a model
- groups with the same name stay apart

## OldBackups



- restoring them
- an incomplete one changes nothing
- who did it is kept where the person exists

## OldSpreadsheets



- into an empty inventory
- over the upgraded inventory
- general means no group

## Connections

- **Uses:** [accounts.models](accounts.models.md), [audit.models](audit.models.md), [core.archives](core.archives.md), [core.models](core.models.md), [inventory.csv_io](inventory.csv_io.md), [inventory.models](inventory.models.md), [inventory.services](inventory.services.md), [inventory.upgrade_to_1_4](inventory.upgrade_to_1_4.md), [tests.helpers](tests.helpers.md)
