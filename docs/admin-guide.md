# Administrator guide

## First steps

1. **Settings:** set the name, the default look and the idle time.
2. **Two-step sign-in:** turn it on for yourself, then consider requiring it for everyone with administrative access.
3. **Locations:** add rooms and shelves, or use “Add numbered boxes” to make several at once.
4. **Categories and groups:** six categories are ready. Each has a “General” group; add more as you need them.
5. **Import** your spreadsheet, or start adding items.
6. **Users:** create an account for each person. Don't share accounts, or the audit log loses its meaning.
7. Make a backup and try restoring it. See [Backup and recovery](backup-and-recovery.md).

## Users and roles

| Role | For |
| --- | --- |
| View Only | People who only need to look things up. Scanning a box shows its contents, without Put, Take or Check |
| Standard User | People who run the inventory: items, stock, boxes, categories, locations, import and export |
| Inventory Manager | The same, plus reading the audit log |
| Administrator | Everything, including accounts, roles, backups and settings |

New users get a temporary password that they replace at first sign-in. Accounts are deactivated, not deleted, so their history stays readable. Deactivating signs the person out at once.

To let one person do one more thing, tick it under “Extra permissions”. To change it for everyone with a role, edit the role. For example, to stop Standard Users from deleting, open Roles, Standard User, and clear “Archive and delete items”. “Add role” makes a new one with any mix of permissions.

If someone loses the phone with their authenticator app, use “Turn off two-step sign-in” on their page. If they lose a phone that stays signed in, remove it from the same page.

## QR labels

Under Locations, print labels for everything, one room or a single place. They are 63 × 38 mm, a common sheet size; print at 100%. Number, name and room are written beside the code.

- The number never changes and is never reused, so renaming or moving a box doesn't need a new label. Edit its room after you move it.
- The code holds only the address of the box. Someone who finds a label can't see anything without signing in.
- The address comes from `SITE_HOST`. If you change that, print the labels again.

## Categories, groups and locations

You can delete one that was never used. One that items have used can be archived once it is empty: it disappears from the lists, but history stays correct.

## Audit log

Filter by person, kind and date. It covers sign-ins, users, permissions, every change to inventory with before and after, settings and backups. Nobody can edit or clear it. Failed sign-ins with an unknown name are shown as “(unknown account)”, because people sometimes type a password there.

If every address in the log is the same `172.…` address, Docker is hiding the real ones. See [Security](security.md#check-that-addresses-are-real).

## Settings

| Setting | Meaning |
| --- | --- |
| Colour theme, font and so on | Used at sign-in and for people who haven't chosen their own |
| Let people choose their own | Turn off to give everyone the same look |
| Stay signed in for days | How long a remembered phone lasts. 0 turns the feature off and ends all of them |
| Idle minutes | After this, a normal session ends; a remembered phone drops to put, take and check |
| Backups | Hour, how many days to keep, and the minimum number to keep |
