# What's in the Box: the manual

What's in the Box is an inventory that you run on your own server. It answers three questions about the things in an office, a lab, a workshop or a school:

- **What do we have?** Two FortiGate firewalls, three laptops, 35 network cables.
- **How many are there?** And is it time to order more?
- **Where is it?** In box A-02, in cabinet A, in the equipment room. Or with Sara, since Monday.

People use it from a browser. The boxes and shelves carry printed labels with a QR code. When you point a phone at one, you see what is inside without opening it.

This manual covers the whole application, from the first installation to the last error message. You don't need to know the application, or read its code, to follow it. It describes version 1.7. If you have an older one, [Changes](../CHANGELOG.md) says what is new.

![The dashboard, with a search box, the shelves for each category, what needs attention, and what was added recently](../docs/images/manual-dashboard.png)

The first page after you sign in: search for something (**1**), see what is on the shelves for each category (**2**), what needs attention (**3**), such as things to buy and what is new (**4**). The menu (**5**) leads to everything else.

## Where should you start?

| You are… | Start with | Then |
| --- | --- | --- |
| **A colleague who got an account** | [Tutorial: your first scan](start/first-scan.md) | [Taking and returning things](everyday/taking-and-putting-back.md) |
| **The person who looks after the inventory** | [Tutorial: set up an equipment room](start/set-up-an-equipment-room.md) | [How the inventory is organised](concepts/how-it-fits-together.md) |
| **An administrator of accounts and settings** | [Accounts, roles and permissions](concepts/permissions.md) | [Users and roles](administration/users-and-roles.md) |
| **The person who installs the server** | [Install the server](server/install.md) | [Address and certificate](server/address-and-certificate.md) |
| **A developer or security reviewer** | [Application architecture](reference/architecture.md) | [Database](reference/database.md) and [Security architecture](reference/security.md) |
| **Somebody looking at an error message** | [What a message means](problems/messages.md) | The other pages under [Troubleshooting](#troubleshooting) |

## How this manual works

There are four kinds of pages, because there are four different reasons to open a manual:

| Kind | Read it when | Where |
| --- | --- | --- |
| **Tutorial** | You are new, and want to learn by doing something real | [Get started](#get-started) |
| **Explanation** | You want to understand why something works the way it does | [Understand the inventory](#understand-the-inventory) |
| **How-to guide** | You have a task, and want the steps | [Everyday use](#everyday-use), [Manage the inventory](#manage-the-inventory), [Administration](#administration), [Run the server](#run-the-server) |
| **Reference** | You need one exact fact, such as a command or a limit | [Reference](#reference) |

**The same example runs through every page.** It is an organisation with an equipment room, two cabinets and a few numbered boxes. Five people work with it. They, their equipment and their serial numbers are made up.

| Person | Role | In the examples |
| --- | --- | --- |
| Sara Haddad | Standard User | Takes and returns equipment |
| Omar Nasser | Inventory Manager | Keeps the inventory in order |
| Lina Farouk | Administrator | Looks after accounts, settings and backups |
| Tom Becker | View Only | Looks things up |
| Maya Lind | No account | Borrows a laptop now and then |

**Words in bold** are words that you see on the screen, such as **Take** or **Save location**.

**Three kinds of notices** stand out from the text. The colour tells you how careful to be:

> [!NOTE]
> Useful to know. Nothing goes wrong if you skip it.

> [!WARNING]
> Easy to get wrong, and annoying afterwards. You can correct it, but it takes work.

> [!CAUTION]
> Dangerous. You can lose data, or lock people out, and there may be no way back.

## Get started

- [Tutorial: your first scan](start/first-scan.md): ten minutes with a phone and a box
- [Tutorial: set up an equipment room](start/set-up-an-equipment-room.md): from an empty system to labelled boxes

## Understand the inventory

- [How the inventory is organised](concepts/how-it-fits-together.md): models, versions, pieces, counted stock, stock records, locations and groups
- [How locations work](concepts/locations.md): rooms, cabinets, shelves and boxes, and the numbers on them
- [Pieces, counted stock and labels](concepts/pieces-and-counts.md): when to follow each thing, when to count, and when a word is enough
- [Versions, attributes and condition labels](concepts/versions-and-conditions.md): colors and sizes, facts worth knowing, and “opened” or “to be repaired”
- [What happens when stock moves](concepts/stock-and-loans.md): moving, using up, borrowing, giving away and returning
- [Accounts, roles and permissions](concepts/permissions.md): who may do what, and how the application decides
- [How QR labels work](concepts/qr-labels.md): what is in the code, and what a stranger can see

## Everyday use

- [Sign in](everyday/signing-in.md): the first time, on your own phone, and with a second step
- [Find something](everyday/finding-things.md): search, filters, and the catalogue
- [Scan a label](everyday/scanning.md): Put, Take and Check
- [Take and return things](everyday/taking-and-putting-back.md): for yourself, or for somebody else
- [My items](everyday/my-items.md): what you still have, and things of your own
- [Make it easier to read](everyday/theme-and-font.md): theme, font and text size

## Manage the inventory

- [Add items](inventory/adding-items.md): new models, more of the same, and serial numbers
- [Change quantities and move stock](inventory/quantities-and-moving.md): add, take, move, and mark some as used or broken
- [Settings of a model](inventory/model-settings.md): how to keep track, low alerts, attributes and condition labels
- [Colors, sizes and other versions](inventory/versions.md): add them, and combine models that belong together
- [What needs attention](inventory/needs-attention.md): what to buy, refill, repair or check, and a shopping list
- [Edit, archive and delete](inventory/changing-and-removing.md): corrections, photos, and what to do with old things
- [Manage locations](inventory/locations.md): add, rename, move and remove rooms, cabinets and boxes
- [Manage groups](inventory/groups.md): sets such as “Spares”
- [Print labels](inventory/labels.md): sizes, sticker sheets and shelf strips
- [Follow who has what](inventory/who-has-what.md): names, overdue things, and things that are lost
- [Make reports](inventory/reports.md): on paper, as PDF, or by email
- [Import and export](inventory/import-and-export.md): bring in a spreadsheet, or take one out

## Administration

- [Users and roles](administration/users-and-roles.md): accounts, passwords and people who leave
- [Categories](administration/categories.md): what people are asked for
- [Templates](administration/templates.md): settings that fill themselves in for new things
- [Packs and logos](administration/packs.md): ready-made lists to start from
- [Settings](administration/settings.md): every setting, and when to change it
- [Backups](administration/backups.md): make them, check them, restore one from a file
- [Audit log](administration/audit-log.md): who did what, and when

## Run the server

- [Install the server](server/install.md): from an empty machine to the first sign-in
- [Address and certificate](server/address-and-certificate.md): the name people type, and no more browser warnings
- [Set up email](server/email.md): let the server send reports
- [Update and go back](server/update.md): new versions, and the way back
- [Maintain the server](server/maintenance.md): what to check, and how often
- [Secure the server](server/security.md): before other people start to use it
- [Recover from a disaster](server/recovery.md): restore everything, or build a new server

## Reference

- [Permissions](reference/permissions.md): all 19, and what each one opens
- [Configuration file](reference/configuration.md): every line in `.env`, and the secret files
- [Command line](reference/command-line.md): every `./inventoryctl` command
- [CSV columns](reference/csv.md): the exact format of imports and exports
- [Pack format](reference/pack-format.md): write a pack of your own
- [Limits](reference/limits.md): sizes, numbers and times
- [Application architecture](reference/architecture.md): the containers and how they talk
- [Database](reference/database.md): the tables, their relations and their rules
- [Security architecture](reference/security.md): the risks, and what is done about each

## Troubleshooting

- [What a message means](problems/messages.md): messages in the application, with the cause and the solution
- [I can't sign in](problems/cannot-sign-in.md)
- [A label won't scan](problems/label-will-not-scan.md)
- [The site doesn't open, or gives a warning](problems/site-does-not-open.md)
- [The number is wrong, or something is missing](problems/stock-is-wrong.md)
- [An import fails](problems/import-fails.md)
- [A backup or restore fails](problems/backup-fails.md)
- [Behaviour that may surprise you](problems/surprises.md): gaps and limits that we know about
- [Questions people ask](problems/questions.md)

[Words](words.md) explains every term in one or two sentences.

---

Did you find a mistake, or is something missing? [Contributing](../CONTRIBUTING.md) explains how to tell us. Report a security problem [privately](../SECURITY.md).
