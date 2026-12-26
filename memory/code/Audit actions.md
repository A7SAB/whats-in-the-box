---
generated: true
kind: overview
tags: [code/overview]
---

# Audit actions

Every kind of entry in the audit log, from [audit.log](audit.log.md). An empty last column means that the code puts the name together, such as `category.created`, or that only an older version wrote it.

| Code | On screen | Written by |
| --- | --- | --- |
| `login.success` | Signed in | [accounts.middleware](accounts.middleware.md), [accounts.views](accounts.views.md) |
| `login.failed` | Failed sign-in | [accounts.views](accounts.views.md) |
| `login.blocked` | Sign-in blocked after too many attempts | [accounts.views](accounts.views.md) |
| `logout` | Signed out | [accounts.middleware](accounts.middleware.md), [accounts.views](accounts.views.md), [audit.sections](audit.sections.md) |
| `login.confirmed` | Confirmed password | [accounts.views](accounts.views.md) |
| `device.remembered` | Stayed signed in on a device | [accounts.devices](accounts.devices.md) |
| `device.removed` | Signed out a device | [accounts.services](accounts.services.md) |
| `device.reused` | Blocked a copied sign-in cookie | [accounts.devices](accounts.devices.md) |
| `password.changed` | Changed own password | [accounts.services](accounts.services.md) |
| `2fa.enabled` | Turned on two-step sign-in | [accounts.twofactor](accounts.twofactor.md) |
| `2fa.disabled` | Turned off two-step sign-in | [accounts.twofactor](accounts.twofactor.md) |
| `2fa.reset` | Reset two-step sign-in | [accounts.services](accounts.services.md) |
| `2fa.recovery_used` | Used a recovery code | [accounts.twofactor](accounts.twofactor.md) |
| `user.created` | Created user | [accounts.services](accounts.services.md) |
| `user.updated` | Changed user | [accounts.services](accounts.services.md) |
| `user.activated` | Activated user | [accounts.services](accounts.services.md) |
| `user.deactivated` | Deactivated user | [accounts.services](accounts.services.md) |
| `user.password_reset` | Reset password | [accounts.services](accounts.services.md) |
| `user.permissions` | Changed permissions | [accounts.services](accounts.services.md) |
| `role.created` | Created role | [accounts.services](accounts.services.md) |
| `role.updated` | Changed role | [accounts.services](accounts.services.md) |
| `role.deleted` | Deleted role | [accounts.services](accounts.services.md) |
| `category.created` | Created category |  |
| `category.updated` | Changed category |  |
| `category.archived` | Archived category |  |
| `category.restored` | Restored category |  |
| `category.deleted` | Deleted category |  |
| `group.created` | Created group |  |
| `group.updated` | Changed group |  |
| `group.archived` | Archived group |  |
| `group.restored` | Restored group |  |
| `group.deleted` | Deleted group |  |
| `pack.added` | Added pack | [inventory.packs](inventory.packs.md) |
| `pack.updated` | Updated pack | [inventory.packs](inventory.packs.md) |
| `pack.used` | Added from pack | [inventory.packs](inventory.packs.md) |
| `pack.made` | Made a pack to share | [inventory.packs](inventory.packs.md) |
| `pack.removed` | Removed pack | [inventory.packs](inventory.packs.md) |
| `location.created` | Created location |  |
| `location.updated` | Changed location | [inventory.arranging](inventory.arranging.md) |
| `location.archived` | Archived location |  |
| `location.restored` | Restored location |  |
| `location.deleted` | Deleted location |  |
| `product.created` | Added model | [inventory.services](inventory.services.md) |
| `product.updated` | Edited model | [inventory.services](inventory.services.md) |
| `product.deleted` | Deleted model | [inventory.services](inventory.services.md) |
| `product.setup` | Changed settings of a model | [inventory.setups](inventory.setups.md) |
| `version.created` | Added version | [inventory.setups](inventory.setups.md) |
| `version.updated` | Changed version | [inventory.setups](inventory.setups.md) |
| `version.deleted` | Deleted version | [inventory.setups](inventory.setups.md) |
| `template.created` | Created template | [inventory.setups](inventory.setups.md) |
| `template.updated` | Changed template | [inventory.setups](inventory.setups.md) |
| `template.archived` | Archived template | [inventory.setups](inventory.setups.md) |
| `template.restored` | Restored template | [inventory.setups](inventory.setups.md) |
| `template.deleted` | Deleted template | [inventory.setups](inventory.setups.md) |
| `attribute.created` | Created attribute | [inventory.setups](inventory.setups.md) |
| `attribute.updated` | Changed attribute | [inventory.setups](inventory.setups.md) |
| `item.condition` | Changed condition | [inventory.services](inventory.services.md) |
| `item.split` | Split into pieces | [inventory.services](inventory.services.md) |
| `upgrade.template` | Turned an empty model into a template | [inventory.upgrade_to_1_7](inventory.upgrade_to_1_7.md) |
| `upgrade.combined` | Combined under one model | [inventory.setups](inventory.setups.md), [inventory.upgrade_to_1_4](inventory.upgrade_to_1_4.md) |
| `upgrade.rules` | Changed what is asked for | [inventory.upgrade_to_1_4](inventory.upgrade_to_1_4.md) |
| `item.created` | Added item | [inventory.services](inventory.services.md) |
| `item.updated` | Edited item | [inventory.services](inventory.services.md) |
| `item.quantity` | Changed quantity | [inventory.services](inventory.services.md) |
| `item.moved` | Moved stock | [inventory.services](inventory.services.md) |
| `item.put` | Put in | [inventory.services](inventory.services.md) |
| `item.taken` | Took out | [audit.sections](audit.sections.md), [inventory.services](inventory.services.md) |
| `item.given` | Gave out | [audit.sections](audit.sections.md), [inventory.services](inventory.services.md) |
| `item.passed` | Passed on | [audit.sections](audit.sections.md), [inventory.services](inventory.services.md) |
| `item.closed` | Closed a taken-out entry | [audit.sections](audit.sections.md), [inventory.services](inventory.services.md) |
| `item.owner` | Changed owner | [inventory.services](inventory.services.md) |
| `location.checked` | Checked contents | [inventory.services](inventory.services.md) |
| `item.archived` | Archived item | [inventory.services](inventory.services.md) |
| `item.restored` | Restored item | [inventory.services](inventory.services.md) |
| `item.deleted` | Deleted item | [inventory.services](inventory.services.md) |
| `item.lent` | Lent out | [audit.sections](audit.sections.md) |
| `item.returned` | Returned | [audit.sections](audit.sections.md), [inventory.services](inventory.services.md) |
| `itemtype.created` | Created object type |  |
| `itemtype.updated` | Changed object type |  |
| `itemtype.archived` | Archived object type |  |
| `itemtype.restored` | Restored object type |  |
| `itemtype.deleted` | Deleted object type |  |
| `report.created` | Made a report | [documents.services](documents.services.md) |
| `report.emailed` | Emailed a report | [documents.services](documents.services.md) |
| `report.sent` | Email delivered | [documents.management.commands.run_mailer](documents.management.commands.run_mailer.md) |
| `report.failed` | Email failed | [documents.management.commands.run_mailer](documents.management.commands.run_mailer.md) |
| `labels.created` | Made labels | [documents.services](documents.services.md) |
| `attachment.added` | Added file | [inventory.services](inventory.services.md) |
| `attachment.removed` | Removed file | [inventory.services](inventory.services.md) |
| `inventory.exported` | Exported inventory | [documents.services](documents.services.md), [inventory.csv_io](inventory.csv_io.md) |
| `inventory.imported` | Imported inventory | [inventory.csv_io](inventory.csv_io.md) |
| `settings.updated` | Changed settings | [core.management.commands.ctl](core.management.commands.ctl.md), [core.views](core.views.md) |
| `backup.requested` | Requested backup | [core.backups](core.backups.md) |
| `backup.created` | Created backup | [core.backups](core.backups.md) |
| `backup.failed` | Backup failed | [core.backups](core.backups.md) |
| `backup.downloaded` | Downloaded backup | [core.views](core.views.md) |
| `backup.inventory` | Downloaded inventory backup | [core.archives](core.archives.md) |
| `backup.config` | Downloaded configuration backup | [core.archives](core.archives.md) |
| `backup.restore_requested` | Confirmed a restore | [core.views](core.views.md) |
| `backup.restore_failed` | Restore failed | [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md) |
| `backup.inventory_restored` | Restored the inventory | [core.archives](core.archives.md) |
| `backup.config_restored` | Restored the configuration | [core.archives](core.archives.md) |
| `backup.restored` | Restored backup | [core.backups](core.backups.md) |
