# Audit log

[Wiki](../README.md) › Administration

The audit log is the memory of the inventory. It answers “Who took the last one?”, “Why is the number different?” and “Did somebody try to get in?”. Nobody can change or clear it in the application, not even an administrator, and the database refuses changes to it as well.

**You need** the permission “View the audit log”. Inventory Managers and Administrators have it.

## Read an entry

Open **Administration**, and then **Audit log**.

![The audit log, with a search, two filters, and entries that show the values before and after](../../docs/images/manual-audit-log.png)

- **1** Search for a person, an item, or a word from a note.
- **2** Show only one kind, such as Items or Signing in.
- **3** When it happened, in the time zone of the server.
- **4** The value before, and the value after.

An entry that says “Command line” was made on the server, with `./inventoryctl`.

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
| Who had this laptop in March? | Search the log for its name, and set the dates |
| Why does the box have fewer cables? | The page of the cable, under **History**. Look for “Found while checking”: somebody counted |
| Who deleted it? | Search for its name, with the kind **Items** or **Models** |
| Is somebody guessing passwords? | The kind **Signing in**. Many failed attempts from one address are a sign |
| Who changed a setting? | The kind **Settings** |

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
