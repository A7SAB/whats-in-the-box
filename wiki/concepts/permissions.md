# Accounts, roles and permissions

[Wiki](../README.md) › Understand the inventory

An inventory is only useful when people can use it without asking, and only reliable when not everybody can change everything. This page explains how the application finds that balance, and how it decides whether you may do something.

## Three layers

```mermaid
flowchart TD
  U["Account<br/><b>sara</b>"] -- "has one" --> R["Role<br/><b>Standard User</b>"]
  R -- "gives" --> P1["11 permissions<br/>such as “Add items”"]
  U -. "can have" .-> X["Extra permissions<br/>such as “View the audit log”"]
  P1 --> S["What Sara may do"]
  X --> S
```

- An **account** is one person. It has a username and a password.
- A **role** is a set of permissions with a name, such as Standard User. Every account has exactly one.
- A **permission** allows one kind of action, such as printing labels. There are 18.

If one person needs a little more than their role allows, you give them an **extra permission**. The role stays the same for everybody else.

**Looking needs no permission.** Everybody who can sign in can search and read the whole inventory, except for the names of people who have something.

## The four roles

| Role | Made for | Can | Can't |
| --- | --- | --- | --- |
| **View Only** | People who only need to know | Search and look | Change anything at all, or register things of their own |
| **Standard User** | Most colleagues | Run the whole inventory: add, edit, take, move, delete, labels, reports, import, categories, locations | See who has what, read the audit log, manage accounts, settings or backups |
| **Inventory Manager** | The person responsible for the equipment | The same, and see who has what, change owners, close lost things, change templates, read the audit log | Manage accounts, roles, settings or backups |
| **Administrator** | The person responsible for the system | Everything | Nothing. This role can't be limited |

You can change the first three, and make roles of your own. [Permissions](../reference/permissions.md) has the complete table.

> [!NOTE]
> Standard Users can delete. That is deliberate: in a small organisation, the people who use the inventory also keep it tidy, and the audit log records every deletion. If you don't want this, remove **Archive and delete items** from the role.

## How the application decides

Every action goes through the same questions, in this order:

```mermaid
flowchart TD
  A["You select a button"] --> B{"Are you<br/>signed in?"}
  B -- "No" --> B1["The sign-in page.<br/>Afterwards you continue<br/>where you were"]
  B -- "Yes" --> C{"Do you have<br/>the permission?"}
  C -- "No" --> C1["“You don't have<br/>access to this”"]
  C -- "Yes" --> D{"Are you on a phone that<br/>stays signed in, and is it<br/>more than everyday use?"}
  D -- "Yes" --> D1["“Confirm it's you”:<br/>type your password"]
  D -- "No" --> E{"Does it belong to<br/>somebody else?"}
  D1 --> E
  E -- "Yes, and you aren't<br/>a manager" --> E1["“… belongs to Tom Becker, so only they<br/>or an inventory manager can do this.”"]
  E -- "No" --> F{"Is it possible?<br/>Enough stock, no conflict"}
  F -- "No" --> F1["A message that says why"]
  F -- "Yes" --> G["It is done, and<br/>written in the audit log"]
```

Whenever the answer stops you, **nothing has changed**. The check happens before the change, and a change is saved completely or not at all.

You usually don't meet these questions, because the application hides the buttons that you can't use. Tom, with View Only, sees the contents of a box but not **Put**, **Take** and **Check**. The check on the server is what counts, though. Knowing the address of a page doesn't help.

## Example: Tom tries to add an item

**What Tom does:** a colleague sends Tom the address of the **Add item** page, and Tom opens it.

**Why it can't be done:** Tom's role is View Only. It doesn't have the permission “Add items”.

**What Tom sees:**

![The page “You don't have access to this”, with a button to the dashboard](../../docs/images/manual-no-access.png)

**What changed:** nothing.

**What to do:** Tom can ask an administrator for the permission. The administrator opens **Users**, selects Tom, and ticks **Add items** under **Extra permissions**. It works at once. Tom doesn't need to sign in again.

> [!NOTE]
> The page doesn't say which permission is missing. If you ask for access, tell your administrator what you wanted to do, and send the address of the page. The table in [Permissions](../reference/permissions.md#which-page-needs-which-permission) shows what it needs.

## A phone that stays signed in

You can tick **Keep me signed in** on your own phone. Scanning then works without a password for weeks. If such a phone gets lost, whoever finds it could use it. So it can do less:

| Without the password | Only with the password |
| --- | --- |
| Search and look | Edit or delete items |
| Put, take and check | Import, export and reports |
| Add items, change quantities | Categories, groups, locations and packs |
| Print labels | Users, roles, settings and backups |
| See who has what, if your account may | The audit log |

For the right column, the application asks for the password once: “Confirm it's you”. From then on you have a normal session on that phone, until it ends.

## Who can see names

Who has the laptop is useful to a manager, and nobody else's business. Everybody sees *that* it is in use. The name and the reason are visible only to:

- the person who has it, and the person who gave it to them,
- the owner, if it is a personal thing,
- accounts with **See who has what, and what was given out**,
- accounts with **View the audit log**, because the names are in there.

Everybody else reads “Used by someone”.

## Rules that protect the system

- **Nobody can give away more than they have.** With “Create users” but without “Change settings”, you can't make an account that can change settings. You also can't reset the password of an account that has more permissions than yours. Otherwise you could borrow its power.
- **Nobody can change their own role or permissions.** Another administrator has to do it.
- **The last administrator can't be removed.** The application refuses: “This is the last active administrator. Make someone else an administrator first.”
- **Accounts are deactivated, never deleted.** Otherwise the history would lose its names.

## Related subjects

- [Users and roles](../administration/users-and-roles.md) has the steps.
- [Security architecture](../reference/security.md) explains sign-in, sessions and passwords in detail.
