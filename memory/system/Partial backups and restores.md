---
kind: system
tags: [system]
---

# Partial backups and restores

Next to the [complete one](Backups.md), in [core.archives](../code/core.archives.md):

| | Inventory (`.zip`) | Configuration (`.config`) |
| --- | --- | --- |
| Holds | Everything in the inventory, with files | Settings, roles, users |
| Locked | No | Always, with a passphrase |
| Restoring leaves alone | Users, settings, the audit log | The inventory, the audit log, your own account |

- The scheduler does the restore ([Table RestoreJob](../code/Table%20RestoreJob.md)), after a complete backup.
- Ids stay the same, so labels keep working. See [Label numbers never change](../decisions/Label%20numbers%20never%20change.md).
- Rows are checked against a list of tables, and files get new names until the database has changed over.
- Users who aren't in the file are deactivated, not deleted.
- The address isn't taken over, so another server can start from the same configuration.
- An inventory from 1.2 or 1.3 goes through [inventory.upgrade_to_1_4](../code/inventory.upgrade_to_1_4.md), and one from before templates through [inventory.upgrade_to_1_7](../code/inventory.upgrade_to_1_7.md).

**A new table in the inventory must be added to `MODELS` there**, parents first, or it is missing from the backup. Tests: [tests.test_archives](../code/tests.test_archives.md).
