# Audit log

[Wiki](../README.md) › Administration

Who did what, and when. Nobody can change or clear it, not even an administrator.

**Who can do this:** accounts with the permission “View the audit log”. Inventory managers and administrators have it.

## What is in it

- Every change to items, quantities, places, categories and groups, with the values before and after
- Taking, giving and putting back, with names and reasons
- Signing in, failed attempts, remembered phones and passwords being changed, never the password itself
- Users, roles and settings
- Imports, exports, reports, labels and backups

Things done with `./inventoryctl` on the server are shown as “Command line”.

## Find something

Open **Administration**, **Audit log**. Search for a person, an item or a note, and narrow it down by kind and date.

If you may read the log, the pages of items and models also show their own **History**, with the latest ten entries. That is the quickest way to see what happened to one thing. Everything before that is in the log itself.

## Examples

| Question | Where to look |
| --- | --- |
| Who had this laptop last month? | Its own page, under History. For longer ago, search the log for its name |
| Why is the number different? | The item's page, under History. “Found while checking” means that somebody counted |
| Who deleted it? | Search for its name, with Kind set to Items or Models |
| Did somebody try to get in? | Kind set to Signing in |

## Good to know

- “(unknown account)” is a failed sign-in with a name that doesn't exist. The name isn't kept, because people sometimes type their password there.
- If every address is the same `172.…` address, Docker hides the real ones. See [Security](../../docs/security.md#check-that-addresses-are-real).
- The log has names in it that other people can't see. Give the permission only to people who may know them.
