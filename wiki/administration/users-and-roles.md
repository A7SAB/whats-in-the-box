# Users and roles

[Wiki](../README.md) › Administration

**Who can do this:** “Create, edit and deactivate users” for accounts, and “Manage roles and grant extra permissions” for roles. Administrators have both.

## The four roles

| Role | For |
| --- | --- |
| View Only | People who only look things up |
| Standard User | People who run the inventory: items, stock, places, categories, labels, reports, import and export |
| Inventory Manager | The same, and they see who has what, change owners, and read the audit log |
| Administrator | Everything, including accounts, roles, backups and settings |

## Add somebody

1. Open **Administration**, **Users**, and select **Add user**.
2. Type a username and a temporary password. With an email address, they can sign in with that too.
3. Choose the role, and select **Add user**.
4. Tell them the address and the password. They choose their own password when they first sign in.

## Let one person do more

Open the person and tick it under **Extra permissions**. Their role stays the same.

## Change what a role can do

Open **Roles** and choose the role. This changes it for everyone who has it. For example, clear “Archive and delete items” for Standard User, and they can't delete any more.

**Add role** makes a new one with any mix of permissions.

## All permissions

Everybody who is signed in can look and search. The rest needs a permission:

| Permission | View Only | Standard | Manager | Administrator |
| --- | :-: | :-: | :-: | :-: |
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
| Manage locations | | ✓ | ✓ | ✓ |
| See who has what, and what was given out | | | ✓ | ✓ |
| Change owners, manage personal items, and close taken-out entries | | | ✓ | ✓ |
| View the audit log | | | ✓ | ✓ |
| Create, edit and deactivate users | | | | ✓ |
| Manage roles and grant extra permissions | | | | ✓ |
| Create and download backups | | | | ✓ |
| Change settings | | | | ✓ |

This is how it is after the installation. You can change every role except Administrator, which always has everything.

## Somebody can't get in

Open their page under **Users**:

| Problem | What to do |
| --- | --- |
| Forgot their password | Type a new one and select **Set temporary password**. It signs them out everywhere |
| Lost the phone with the authenticator app | **Turn off two-step sign-in**. They turn it on again with the new phone |
| Lost a phone that stays signed in | **Remove** it from the list of devices |
| Too many wrong passwords | Wait 15 minutes. It passes by itself |

## Somebody leaves

1. Open their page. It says how many things they still have to put back, and how many personal things are registered under their name.
2. Get those back first, or hand them to somebody else.
3. Select **Deactivate account**. They are signed out at once.

Accounts are deactivated, not deleted, so that the history stays readable. You can activate one again.
