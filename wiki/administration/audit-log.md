# Audit log

[Wiki](../README.md) › Administration

The audit log is the memory of the inventory. It answers “Who took the last one?”, “Why is the number different?” and “Did somebody try to get in?”. Nobody can change or clear it in the application, not even an administrator, and the database refuses changes to it as well.

**You need** the permission “View the audit log”. Inventory Managers and Administrators have it.

## Read an entry

Open **Administration**, and then **Audit log**.

![The audit log, with sections, filters, and entries under a heading for each day](../../docs/images/manual-audit-log.png)

- **1** The sections. Each shows how many entries it has.
- **2** Search for a person, an item, or a word from a note. **Who** shows what one person did, and **From** and **To** choose the days. The numbers in the sections follow, so you see where the matches are.
- **3** The day. The times below it are in the time zone of the server.
- **4** The value before, and the value after. Of a long list you see the first three. Select “more” for the rest.

| Section | What is in it |
| --- | --- |
| **Items and stock** | Items, models, their settings and versions, quantities, moves and files |
| **Taken and returned** | Who took, gave, passed on, returned or closed something |
| **Places and lists** | Locations, categories, groups, templates, attributes and packs |
| **People and sign-in** | Signing in, failed attempts, users, roles, remembered devices and passwords |
| **System and reports** | Settings, backups, imports and exports, reports, labels, and changes made by an update |

Inside a section, **Kind** shows only a part of it, such as **Models**. **Taken and returned** has only one kind, so the filter isn't there.

An entry that says “Command line” was made on the server, with `./inventoryctl`. Under **Who**, **The server itself** shows these, and what the server did by itself, such as a backup at night.

## What is recorded

- Each change to items, models, their settings and versions, conditions, quantities, places, categories, templates and groups
- Taking, giving, returning and closing, with names and reasons
- Signing in, failed attempts, remembered phones, and changed passwords (never the password itself)
- Users, roles and settings
- Imports, exports, reports, labels and backups

**Looking isn't recorded.** The log doesn't say who opened a page or searched for something.

## Find an answer

| Question | Where to look |
| --- | --- |
| What happened to this firewall? | Its own page. The last ten entries are under **History** |
| Who had this laptop in March? | In the section **Taken and returned**, search for its name, and set the dates |
| Why does the box have fewer cables? | The page of the cable, under **History**. Look for “Found while checking”: somebody counted |
| Who deleted it? | Search for its name, in the section **Items and stock** |
| Is somebody guessing passwords? | The section **People and sign-in**, with the kind **Signing in**. Many failed attempts from one address are a sign |
| Who changed a setting? | The section **System and reports**, with the kind **Settings** |

## Example: find out why five cables are missing

Omar expected 20 cables in Box A-02, and there are 15.

1. He opens the page of the cable, and looks under **History**.
2. The newest entry says that Sara moved 5 from Box A-02 to Box A-01, this morning.
3. He looks in Box A-01, and there they are.

Without the log he would have ordered five new ones.

## Good to know

- **“(unknown account)”** is a failed sign-in with a name that doesn't exist. What was typed isn't kept, because people sometimes type their password in that field.
- **Every address is the same, and starts with `172.`?** Docker then hides the real addresses. See [Check that addresses are real](../server/security.md#check-that-addresses-are-real).
- **The log grows.** Nothing is ever removed from it. For a normal organisation this doesn't matter: a million entries fit on any disk.

> [!WARNING]
> The log contains names and reasons that other people can't see. Give this permission only to people who may know who has what.
