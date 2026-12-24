# Administrator guide

The pictures show made-up sample data.

## First steps

1. **Settings:** set the name at the top left, your logo, the default look and the idle time.
2. **Two-step sign-in:** turn it on for yourself, then consider requiring it for everyone with administrative access.
3. **Locations:** add rooms, their cabinets and shelves, and the boxes and drawers in those. “Add numbered places” makes several at once.
4. **Categories and groups:** six categories are ready, and a [pack](packs.md) adds more for your kind of place, such as a lab or a workshop. Each can have a picture and decides what people are asked for. Groups are optional and can hold things from any category.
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
| Inventory Manager | The same, plus the audit log, who has what, and changing owners |
| Administrator | Everything, including accounts, roles, backups and settings |

New users get a temporary password that they replace at first sign-in. Accounts are deactivated, not deleted, so their history stays readable. Deactivating signs the person out at once.

To let one person do one more thing, tick it under “Extra permissions”. To change it for everyone with a role, edit the role. For example, to stop Standard Users from deleting, open Roles, Standard User, and clear “Archive and delete items”. “Add role” makes a new one with any mix of permissions.

Before you deactivate somebody, their page shows how many things they still have to put back, and how many personal things are registered under their name.

If someone loses the phone with their authenticator app, use “Turn off two-step sign-in” on their page. If they lose a phone that stays signed in, remove it from the same page.

## Who has what

Everybody sees that a thing is in use and where it belongs. The names, the reasons and the list of things given out are for people with **“See who has what, and what was given out”**. Inventory managers and administrators have it. To let one more person see them, tick it under “Extra permissions”. After the update from version 1.5, roles that could read the audit log have it as well, because the names are in there.

With it, “In use” has two more buttons:

- **Given out:** what left for good. “Put back” brings something back after all.
- **Report:** a PDF of what is in use, given out, or both, by person or by category, with signature lines if you want them. Print, save, share or email it.

**“Change owners, manage personal items, and close taken-out entries”** is a second permission, also for inventory managers. “Close” ends an entry for something that is lost, broken or no longer followed. Its piece is archived. Nothing is ever removed from the audit log.

The dashboard lists what is overdue, or has been out for more than 30 days without a date.

## Categories: what people are asked for

Only the name is always needed. Everything else is optional until you say otherwise, for each category, under Administration, Categories:

| Setting | Meaning |
| --- | --- |
| How things are followed | *Piece by piece* gives each one its own number and place, and taking one asks who gets it, for example devices. *Only counted* keeps an amount per place, and taking only counts down, for example pens |
| Serial numbers | Not asked, optional, or must be filled in. A piece's serial number can't be used twice |
| Description, brand, model number, part number | Not asked, optional, or must be filled in |
| Extra details | Your own, such as “Warranty until” or “MAC address”, optional or required |

Require as little as you can. People who don't know a number type something to get past the form, and then nobody can trust the numbers.

When you change how things are followed, what is already there stays as it is. Use “Split into pieces” on an item's page to follow it piece by piece from then on.

<img src="images/add-item.png" alt="The Add item form: categories with pictures, the name, the place and the quantity" width="700">

This is what people fill in. Only the name is required here.

## Groups

A group collects things from any category, for example “Spares” or “New branch kit”. An item can be in several, or in none. Add them under Administration, Groups, and put items in from the catalogue: tick them and select Groups.

## Packs

Under Administration, Packs, you find ready-made lists for eight kinds of places, and you can add packs and logos of your own. See [Packs](packs.md).

<img src="images/packs.png" alt="The Packs page with eight ready-made packs" width="900">

## Locations

A location has up to three levels: a room, a cabinet, rack or shelf in it, and what is in that. For example Server Room, Cabinet 2, Drawer 3. Only the room is needed, so Store and Store, Box 7 are fine too. When you rename a room or a cabinet, everything in it moves along, and the numbers on the labels stay the same.

<img src="images/locations.png" alt="The list of locations: a store room with a cabinet, its shelves and boxes" width="900">

## The address of the site

Set it under Settings, Address. It is what the QR labels contain.

1. Let the name point to the server first, in your DNS or router.
2. Type it under Settings, save, and open the new address. Its certificate is made at the first visit.

The address you had before keeps working, so printed labels do too. The address from the installation always works, so you can't lock yourself out. With your own certificate (`TLS_MODE=files`), that must contain the new name.

## After updating from 1.3 to 1.4

The update sorts what you have into models. Nothing is added up or dropped: quantities, places, loans, files, history, `/items/…` addresses and printed labels stay the same.

- Items with the same category, name, brand, model number, part number and unit are combined under one model. Capitals and outer spaces don't matter. Each combination is in the audit log under “Upgrade to 1.4”.
- An item with a serial number, or of a type or category that required one, becomes piece #1, #2 and so on. Any other item stays one record with its amount.
- Object types are gone. Their extra details moved to the categories that used them. The built-in “Device” type no longer requires a serial, brand or model number. Requirements that you made yourself are kept.
- Groups are no longer part of a category. The automatic “General” ones are gone. Where two categories had a group with the same name, they are now called, for example, “Switches – Spares”. Rename or merge them as you like.
- Serial numbers such as “n/a” are kept as they are. Filter the catalogue by brand or category to find and clear them.

## QR labels

Tick places under Locations, or items in the catalogue, and select Labels. There are two shapes:

- **Every label the same size**, for boxes, drawers and label sheets.
- **Shelf strip**, for the narrow front edge of a shelf. You choose the height, from 14 mm with a QR code and from 8 mm without, and each strip becomes as long as its text needs.

For the first, choose a ready-made size or type your own: from 45 × 22 mm, below which phones can't read the code reliably, to 194 × 281 mm, the most that fits on A4. The preview shows the real pages. Print at 100% or “Actual size”. If a label sheet is partly used, say how many are gone.

<img src="images/labels.png" alt="The label page, with sizes on the left and the A4 preview on the right" width="900">

- The number never changes and is never reused, so renaming or moving a box doesn't need a new label. Edit its room after you move it.
- **Anyone who scans a shelf or box label sees what is in it, without signing in:** names and quantities, nothing else. **An item's own label** shows its name, category, brand, model number, whether it is in use, and where it belongs. It never shows who has it, who owns it, its serial number or notes. Putting in, taking out and checking need an account. To require an account for looking too, turn this off under Settings.
- The code on the label contains a secret part, so nobody can look through your shelves by trying numbers. Shelf labels from before version 1.3 and item labels from before 1.6.1 don't have it. They still work, but ask for a sign-in. Print them again if everybody should be able to read them.
- The address comes from Settings. After you change it, printed labels keep working for as long as the old name still points to the server. See [Names instead of IP addresses](network.md).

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
| Name at the top left, and logo | Also on the sign-in page |
| Address | The name that people type and that QR labels contain, and other names that also work |
| Colour theme, font and so on | Used at sign-in and for people who haven't chosen their own |
| Let people choose their own | Turn off to give everyone the same look |
| Stay signed in for days | How long a remembered phone lasts. 0 turns the feature off and ends all of them |
| Idle minutes | After this, a normal session ends; a remembered phone drops to put, take and check |
| Backups | Hour, how many days to keep, and the minimum number to keep |
