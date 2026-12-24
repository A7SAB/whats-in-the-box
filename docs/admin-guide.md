# Administrator guide

## First steps

1. **Settings:** set the name at the top left, your logo, the default look and the idle time.
2. **Two-step sign-in:** turn it on for yourself, then consider requiring it for everyone with administrative access.
3. **Locations:** add rooms and shelves, or use “Add numbered boxes” to make several at once.
4. **Categories and groups:** six categories are ready. Each can have a picture and a usual object type. Each has a “General” group; add more as you need them.
5. **Import** your spreadsheet, or start adding items.
6. **Users:** create an account for each person. Don't share accounts, or the audit log loses its meaning.
7. Make a backup and try restoring it. See [Backup and recovery](backup-and-recovery.md).

## The first administrator

There is no default username or password. You choose both on the server, after the first start:

```
./inventoryctl create-admin yourname
```

It asks for a password of at least 12 characters. Everyone else gets an account of their own from you, under Users.

Forgot the password? On the server: `./inventoryctl user reset-password yourname`.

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

## Serial numbers

You decide per category, when you create it or later under Categories and groups:

| Setting | Meaning |
| --- | --- |
| Not needed | The form doesn't ask. This is the standard for new categories |
| Optional | People can fill it in |
| Required | Every piece is a record of its own, with a serial number that nothing else has |

Use Required for devices such as switches and laptops, not for pens or cables. You can only turn it on for an existing category when all its items already have a serial number and a quantity of 1. The page tells you if they don't.

## Object types

A type decides which other details people must enter. Three are ready: General item, Device (brand and model required) and Consumable. Add your own, with details only that type has, such as “Warranty until” or “MAC address”.

## QR labels

Tick places under Locations, or items in the catalogue, and select Labels. Choose a ready-made size or type your own: from 45 × 22 mm, below which phones can't read the code reliably, to 194 × 281 mm, the most that fits on A4. The preview shows the real pages. Print at 100% or “Actual size”. If a label sheet is partly used, say how many are gone.

- The number never changes and is never reused, so renaming or moving a box doesn't need a new label. Edit its room after you move it.
- **Anyone who scans a shelf or box label sees what is in it, without signing in:** names and quantities, nothing else. Putting in, taking out and checking need an account. To require an account for looking too, turn this off under Settings.
- The code on the label contains a secret part, so nobody can look through your shelves by trying numbers. Labels printed before version 1.3 don't have it; they still work, but ask for a sign-in.
- The address comes from `SITE_HOST`. If you change that, print the labels again. See [Names instead of IP addresses](network.md).

## Categories, groups and locations

You can delete one that was never used. One that items have used can be archived once it is empty: it disappears from the lists, but history stays correct.

## Sending reports by email

People can always save a report, or share it from a phone. To let the server send it, fill in the `MAIL_` lines in `.env`, put the password in `secrets/mail_password`, then run `./scripts/setup.sh` and `docker compose up -d`. Under Settings you can limit the domains that reports may go to. Emails that can't be delivered are tried again for about five hours.

## Audit log

Filter by person, kind and date. It covers sign-ins, users, permissions, every change to inventory with before and after, settings and backups. Nobody can edit or clear it. Failed sign-ins with an unknown name are shown as “(unknown account)”, because people sometimes type a password there.

If every address in the log is the same `172.…` address, Docker is hiding the real ones. See [Security](security.md#check-that-addresses-are-real).

## Settings

| Setting | Meaning |
| --- | --- |
| Name at the top left, and logo | Also on the sign-in page and on reports |
| Colour theme, font and so on | Used at sign-in and for people who haven't chosen their own |
| Let people choose their own | Turn off to give everyone the same look |
| Stay signed in for days | How long a remembered phone lasts. 0 turns the feature off and ends all of them |
| Idle minutes | After this, a normal session ends; a remembered phone drops to put, take and check |
| Backups | Hour, how many days to keep, and the minimum number to keep |
