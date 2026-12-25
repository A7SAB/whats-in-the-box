# Backups

[Wiki](../README.md) › Administration

**Who can do this:** accounts with the permission “Create and download backups”. Only administrators can save or restore the server configuration.

## What happens by itself

Every night, at 02:00 unless you change it, the server saves everything in one file. It keeps them for 30 days, and always at least the newest 7.

**Two things you must do yourself:**

1. **Put the backups on another disk or a network share**, with `BACKUP_PATH` in `.env`. A backup on the same disk is lost together with that disk.
2. **Save the server's own files** with `./scripts/backup-server-files.sh`, after the installation and after every change to `.env`. Passwords and keys aren't in the other backups on purpose.

## The kinds

| Backup | What is in it | How to restore |
| --- | --- | --- |
| Everything | The whole system | On the server, with `./inventoryctl restore` |
| Inventory only | Items, categories, groups, places, loans, photos and files. Also a list for Excel | In the browser |
| Server configuration | Users, roles, settings and logo, locked with a passphrase | In the browser |

**Without the passphrase nobody can open the configuration, not even you.** Write it down.

## Make one now

Open **Administration**, **Backups**, and select **Back up now**. Reload the page after a few seconds. Do this before a large import, or before you delete a lot.

## Restore one part

1. Under **Restore one part**, choose the file and select **Check the file**. Nothing changes yet.
2. Read what is in it, and compare the date.
3. Type your password and confirm.

**The part is replaced completely.** With an inventory backup, everything that was entered since then is gone. A full backup of the present state is saved first, so you can go back.

After restoring a configuration, everybody except you signs in again, and accounts that aren't in the file are deactivated.

## Restore everything

This is done on the server, and stops the site for a moment. Follow [Backup and recovery](../../docs/backup-and-recovery.md#restore). Moving to a [new server](../../docs/backup-and-recovery.md#rebuild-on-a-new-server) is described there too.

## Keep them safe

Full and inventory backups aren't encrypted, and have personal data in them. Lock copies away, or keep them on an encrypted disk.

**Try a restore on a spare machine twice a year.** Only then do you know that your backups work.
