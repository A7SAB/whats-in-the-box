---
kind: project
tags: [project]
---

# Upgrade from 1.3 to 1.4

The largest change to the data so far: object types went away, [models](../decisions/Models%20above%20items.md) came, and [groups](../topics/Groups%20and%20saved%20filters.md) became free.

- The work is one plain function in [inventory.upgrade_to_1_4](../code/inventory.upgrade_to_1_4.md), used by migration 0010 **and** when a backup of the inventory from 1.2 or 1.3 is restored, so both give the same result.
- It works on plain rows and never looks at the present tables. **Don't change it when those change.** Add a next step instead.
- Items with the same category, name, brand, numbers and unit came under one model, ignoring capitals.
- One with a serial number became a piece. An amount stayed an amount.
- Extra details moved from the object type to the category.
- The built-in “Device” rules became optional. Rules that somebody chose stayed.
- Every combination is in the audit log, as “Upgrade to 1.4”.

What people see of it is in [the administrator guide](../../docs/admin-guide.md). Tests: [tests.test_upgrade](../code/tests.test_upgrade.md). All steps: [Migrations](../code/Migrations.md).
