# Permissions

[Wiki](../README.md) › Reference

All 19 permissions, the roles that have them, and what each one opens. [Accounts, roles and permissions](../concepts/permissions.md) explains how it works.

Everybody who is signed in can search, look, use **My items** and change their own password, without any permission. The table shows the roles as they are after the installation. An administrator can change all of them except Administrator.

## The roles

| Permission | View Only | Standard User | Inventory Manager | Administrator |
| --- | :-: | :-: | :-: | :-: |
| **Inventory** | | | | |
| Put, take and check by scanning a QR label | | ✓ | ✓ | ✓ |
| Add items | | ✓ | ✓ | ✓ |
| Edit item details, photos and files | | ✓ | ✓ | ✓ |
| Change quantities and move stock | | ✓ | ✓ | ✓ |
| Archive and delete items | | ✓ | ✓ | ✓ |
| Import from CSV | | ✓ | ✓ | ✓ |
| Make reports and export to CSV | | ✓ | ✓ | ✓ |
| Send reports by email | | ✓ | ✓ | ✓ |
| Print labels | | ✓ | ✓ | ✓ |
| Manage categories and groups | | ✓ | ✓ | ✓ |
| Manage templates, and change what they lock | | | ✓ | ✓ |
| Manage locations | | ✓ | ✓ | ✓ |
| See who has what, and what was given out | | | ✓ | ✓ |
| Change owners, manage personal items, and close taken-out entries | | | ✓ | ✓ |
| **Administration** | | | | |
| View the audit log | | | ✓ | ✓ |
| Create, edit and deactivate users | | | | ✓ |
| Manage roles and grant extra permissions | | | | ✓ |
| Create and download backups | | | | ✓ |
| Change settings | | | | ✓ |

An account with at least one permission from **Administration** has *administrative access*. The setting **Require two-step sign-in** is for these accounts.

## What each one allows

| Permission | Short name | What it allows |
| --- | --- | --- |
| Put, take and check by scanning a QR label | `boxes.use` | **Put**, **Take**, **Check** and **Undo** on the page of a place. Taking, returning and passing on from the page of an item |
| Add items | `items.add` | **Add item**, **Add more**, **Put in as new**, **Register something of mine**. Adding files to an item |
| Edit item details, photos and files | `items.edit` | **Edit**, **Settings**, **List one that you don't have yet**, **Fill in serial numbers**, putting things in groups, adding and removing files. Together with the permission to archive and delete also **Combine with similar items** |
| Change quantities and move stock | `stock.update` | **Take** and **Add** on the page of a counted item, changing its condition, **Move to another location**, **Split into pieces**. Also taking, returning and passing on |
| Archive and delete items | `items.delete` | **Archive**, **Restore** and **Delete** for items and models |
| Import from CSV | `inventory.import` | **Import**. Creating missing categories and places also needs the permission for those |
| Make reports and export to CSV | `inventory.export` | **Report**, **Export** and the **Shopping list** |
| Send reports by email | `reports.send` | **Send with the PDF** |
| Print labels | `labels.print` | **Label**, **Labels** |
| Manage categories and groups | `catalogue.manage` | The pages Categories, Groups and Packs, and making attributes that don't exist yet |
| Manage templates, and change what they lock | `templates.manage` | The templates on the page Categories and templates, and changing locked parts in the settings of a model. Using a template needs only “Add items” |
| Manage locations | `locations.manage` | The page Locations: adding, moving, archiving and deleting places. Also adding a place while adding an item |
| See who has what, and what was given out | `holders.view` | Names and reasons, **Given out**, the report on who has what |
| Change owners, manage personal items, and close taken-out entries | `holders.manage` | **Owned by** on existing things, personal things of others, **Close** |
| View the audit log | `audit.view` | The audit log, and **History** on the pages of items and models |
| Create, edit and deactivate users | `users.manage` | The page Users |
| Manage roles and grant extra permissions | `roles.manage` | The page Roles, and **Extra permissions** on the page of a user |
| Create and download backups | `backups.manage` | The page Backups. The configuration also needs the three permissions for users, roles and settings |
| Change settings | `settings.manage` | The page Settings |

The short names are for the [command line](command-line.md#users), for example `./inventoryctl user grant sara holders.view`.

## Which page needs which permission

If somebody sees “You don't have access to this”, look at the address of the page:

| The address contains | Permission |
| --- | --- |
| `/b/4/put`, `/b/4/take`, `/b/4/check` | Put, take and check by scanning a QR label |
| `/items/new/` | Add items |
| `/items/12/edit/`, `/models/3/edit/`, `/models/3/settings/`, `/models/3/versions/`, `/models/3/serials/`, `/items/groups/` | Edit item details, photos and files |
| `/items/12/move/`, `/items/12/stock/`, `/items/12/split/` | Change quantities and move stock |
| `/items/12/delete/`, `/items/12/archive/` | Archive and delete items |
| `/items/import/` | Import from CSV |
| `/items/export/`, `/report/`, `/attention/shopping/` | Make reports and export to CSV |
| `/labels/` | Print labels |
| `/manage/categories/` | Manage categories and groups, or manage templates. Each shows its own buttons |
| `/manage/groups/`, `/manage/packs/` | Manage categories and groups |
| `/manage/templates/…` | Manage templates, and change what they lock |
| `/manage/locations/` | Manage locations |
| `/given/`, `/report/who-has-what/` | See who has what, and what was given out |
| `/manage/users/` | Create, edit and deactivate users |
| `/manage/roles/` | Manage roles and grant extra permissions |
| `/manage/audit/` | View the audit log |
| `/manage/backups/` | Create and download backups |
| `/manage/settings/` | Change settings |

The numbers are only examples.

## Rules that no permission can override

- Nobody can change their own role or permissions, or deactivate themselves.
- Nobody can give others, or take over an account with, more than they have themselves.
- The last active administrator can't be removed, and the role Administrator can't be limited.
- Nobody can change or delete an entry in the audit log.
- A phone that stays signed in can use only five of these without the password: `boxes.use`, `stock.update`, `items.add`, `labels.print` and `holders.view`.
