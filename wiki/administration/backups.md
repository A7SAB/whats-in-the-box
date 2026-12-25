# Backups

[Wiki](../README.md) › Administration

Someday a disk will fail, or somebody will import the wrong file over the right one. This page shows how backups work, how to make and check one, and how to restore one in the browser. If the server itself is gone, or nobody can sign in, see [Recover from a disaster](../server/recovery.md).

**You need** the permission “Create and download backups”. Only a full Administrator can save or restore the configuration of the server, or restore a full backup, because both hold all accounts.

## Before you need one

The server makes a full backup every night at 02:00, by itself. Two things it can't do for you:

1. **Put the backups on another disk.** After the installation, they are on the same disk as the inventory. If that disk fails, you lose both. Whoever looks after the server sets `BACKUP_PATH`: see [Maintain the server](../server/maintenance.md#put-backups-on-another-disk).
2. **Save the files of the server itself.** Passwords and keys aren't in the nightly backup, on purpose. One command saves them: see [Save the server's own files](../server/maintenance.md#save-the-servers-own-files).

> [!CAUTION]
> Without the first step, a broken disk means that your whole inventory is gone. No setting in the browser can prevent that.

## Four kinds of backups

| Backup | What is in it | Made | Restored |
| --- | --- | --- | --- |
| **Everything** (`.tar`) | The whole database, all photos and files | Every night, or with **Back up now** | In the browser, or on the server by command |
| **Inventory only** (`.zip`) | Items, models, categories, groups, places, who has what, photos and files. Also a list for Excel | **Download inventory** | In the browser |
| **Server configuration** (`.config`) | Accounts with their passwords, roles, settings, logo. Locked with a passphrase | **Download configuration** | In the browser |
| **Server files** (`.tar.enc`) | The configuration file, keys and certificates | By command on the server | By command on the server |

**Which one do you need?** Normally none: the nightly one is enough. Download an *inventory only* backup before a large import, because you can restore it yourself in a minute. Use the two parts together to move to another server, or to give a second branch the same accounts.

## Make a backup now

![The Backups page, with buttons for the three kinds, a form to restore from a file, and the list of full backups](../../docs/images/manual-backups.png)

Open **Administration**, and then **Backups**.

- **Back up now** (**1**) makes a full backup on the server. You see “Backup requested. It starts within a few seconds; reload to see it.” Reload the page: the new file is in the list below (**5**), and you can download it.
- **Download inventory** (**2**) gives you a file straight away.
- **Download configuration** (**3**) first asks for a passphrase of at least 12 characters, twice.

> [!CAUTION]
> Write the passphrase down, and keep it somewhere else than the file. Without it, nobody can open the configuration backup: not you, and not the people who made the application.

## Restore from a file

You can upload a full backup (`.tar`), an inventory (`.zip`) or a configuration (`.config`). It may come from an older version, or from another server.

### Restore a part

Omar imported an old spreadsheet, and all quantities are wrong. Lina made an *inventory only* backup an hour before.

```mermaid
flowchart TD
  A["Choose the file, and<br/>select <b>Check the file</b>"] --> B{"Is it complete,<br/>and not damaged?"}
  B -- "No" --> B1["A message.<br/>Nothing changes"]
  B -- "Yes" --> C["You see what is in it,<br/>and how old it is"]
  C --> D["You type your password, and<br/>select <b>Replace the inventory</b>"]
  D --> E["The server first saves<br/>a full backup of now"]
  E --> F{"Did the replacing<br/>work?"}
  F -- "Yes" --> G["Restored"]
  F -- "No" --> H["Everything stays<br/>as it was"]
```

1. Under **Restore from a file**, choose the file, and the passphrase if it is a configuration.
2. Select **Check the file** (**4** in the picture above). Nothing changes yet.
3. Read what is in the file, and when it was made:

    ![The question before a restore: what the file holds, a field for the password, and the button to replace the inventory](../../docs/images/manual-restore-confirm.png)

4. Is it the right one (**1**)? Type your password (**2**), and select **Replace the inventory** (**3**).
5. You see “Restore started. A full backup is saved first. Reload this page to follow it.” After some seconds, the restore is in the list **Latest restores**, with the word “Restored”.

> [!CAUTION]
> **A part is replaced completely, not combined.** Everything that anybody entered after the backup was made is gone from the inventory. Tell your colleagues to stop for five minutes before you start.

**Did you choose the wrong file?** The state from just before is saved. The list names that file under “State before it”. It is a full backup: download it from the list **Full backups on the server**, and [restore it](#restore-everything).

### Restore everything

A full backup replaces **the whole system**: the inventory, all accounts, roles and settings, and also the audit log. Use a part instead, if that is enough.

1. If the backup is still on the server, download it from the list **Full backups on the server** (**5**).
2. Under **Restore from a file**, choose the `.tar` file, and select **Check the file**. A large one takes a while.
3. Read when it was made, how many items and users are in it, and which version saved it.
4. Look for a red line. “Your account … isn't active in this backup” means that you can't sign in with your own account afterwards. Continue only if you know another account that is in the backup, with its password from that time.
5. Type your password, and select **Replace everything**.
6. The site closes for a moment. Everybody sees “A backup is being restored”, and the page tries again by itself.
7. Sign in, **with the password that you had when the backup was made**. The restore is in the list **Latest restores**.

A backup from an older version is brought to the present version. If that doesn't work, everything is put back as it was, and the list says “Failed:”.

> [!CAUTION]
> Everything that anybody entered after the backup was made is gone, and so are the entries in the audit log from that time. The state from just before is saved first, as a full backup. Its name is under “State before it”, so you can return to it in the same way.

**Is the backup from another server?** Accounts and passwords work. Two-step sign-in doesn't, because that server had another key. If all administrators in the backup use it, somebody with access to the server has to [turn it off](../server/recovery.md#without-the-server-files) for one of them. Restore the *inventory only* backup instead, if you don't need the accounts.

### What changes, and what stays

This is about the two parts. A full backup replaces all of it.

| | After restoring the inventory | After restoring the configuration |
| --- | --- | --- |
| Items, places, photos, who has what | Replaced | Stay |
| Accounts, roles, settings | Stay | Replaced, except the address of the site |
| **Your own account** | Stays | Stays as it is, so that you can't lock yourself out |
| Accounts that aren't in the file | Stay | Are deactivated |
| Who has to sign in again | Nobody | Everybody except you |
| Printed labels | Keep working, for places that are in the backup | Keep working |
| The audit log | Stays, and gets an entry about the restore | The same |

### When a file is refused

In all of these cases, nothing changes.

| Message | Cause | What to do |
| --- | --- | --- |
| “This is not an inventory backup, or it is damaged.” | Another file, or a download that was cut off | Compare the size with the original, and download it again |
| “This file is not a valid backup, or it is damaged.” or “The backup is damaged: …” | The same, for a full backup | The same |
| “The passphrase is wrong, or the file is damaged.” | A typing mistake, or you left the passphrase empty | Try again. Look for Caps Lock |
| “Only an administrator can restore a configuration.” or “… a full backup.” | Your account doesn't have all administrative permissions | Ask an administrator |
| “This backup has no active administrator, so restoring it would lock everyone out.” | The application protects you | Use another file |
| “This backup comes from a newer version of the application. Update first, then restore.” | An old version can't know what is new | [Update the server](../server/update.md) |
| “That isn't your password.” | It asks for the password of **your account**, not for the passphrase | Type the password that you sign in with |

[A backup or restore fails](../problems/backup-fails.md) has the messages that appear later, while the server is working.

## Is your backup good?

A backup that nobody has ever restored is a hope, not a backup.

- **Each week,** look at the Backups page. The newest full backup should be from last night.
- **Twice a year,** [restore one on a spare machine](../server/recovery.md#practise).

## Keep them safe

> [!WARNING]
> Full backups and inventory backups **aren't encrypted**. They have names, serial numbers and photos in them. A full backup also has the accounts, with passwords in a form that can't be read directly. Keep copies on an encrypted disk, or in a locked drawer, and don't send them by email.
