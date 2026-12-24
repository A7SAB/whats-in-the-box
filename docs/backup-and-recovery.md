# Backup and recovery

## Which backup for what

| Backup | Holds | Restore |
| --- | --- | --- |
| **Everything** (daily, `.tar`) | The whole database and all files | On the server: `./inventoryctl restore` |
| **Inventory only** (`.zip`) | Items, models, categories, groups, locations, loans, pictures, files, and `inventory.csv` for Excel | In the browser or on the command line. Users and settings stay |
| **Server configuration** (`.config`) | Users with their passwords and two-step sign-in, roles, settings, logo. Locked with a passphrase | In the browser or on the command line. The inventory stays |
| **Server files** (`.tar.enc`) | `.env`, secrets, certificates. Locked with a passphrase | On a new server: `./scripts/restore-server-files.sh` |

All of them are made and restored under Administration, Backups, or with the commands below. Only administrators can touch the configuration.

## Restoring one part

Under Backups, choose the file and select “Check the file”. It is examined completely, you see what it holds, and you confirm with your password. A full backup of the current state is saved first, then the part is replaced. Reload the page after a few seconds to see the result.

- **Inventory:** replaced completely. Box and shelf numbers come back as they were, so labels keep working.
- **Configuration:** users, roles and settings are replaced. Accounts that aren't in the file are deactivated, because the audit log still refers to them. Your own account stays as it is, and everyone else signs in again. On the command line there is no “own account”, so the accounts in the file are the ones that work.
- Recovery codes for two-step sign-in only keep working on a server with the same secrets. The authenticator app works either way.

## What happens by itself

Every day at 02:00 the scheduler writes one file to `BACKUP_PATH`, such as `inventory-20260101-020000.tar`. It holds the whole database, every photo and file, and a list of checksums. A `.sha256` file is written beside it. Files older than 30 days are deleted, but the newest 7 always stay. You can change the hour and both numbers under Settings.

A missed or failed backup is retried every 30 minutes. `./inventoryctl health` warns when the newest is over 26 hours old.

**Two things to do yourself:**

- Point `BACKUP_PATH` at another disk or a network share. A backup on the same disk doesn't survive that disk. The folder must be writable by user 10001: `sudo chown 10001:10001 /mnt/backups`.
- Run `./scripts/backup-server-files.sh` after installing and after every change to `.env`. It saves `.env`, the secrets and the certificate authority in one locked file. They aren't in the other backups on purpose. Without `field_encryption_key`, everyone with two-step sign-in has to set it up again; nothing else is lost.

## Offline copies

Copy the `.tar` and `.sha256` files to a USB disk, or download them under Administration, Backups. Check a copy with `sha256sum -c inventory-20260101-020000.tar.sha256`. Backups aren't encrypted and contain personal data, so use an encrypted disk and lock it away.

## Restore

```
./inventoryctl backup list
./inventoryctl restore inventory-20260101-020000.tar
```

This stops the website, checks every file in the backup, saves the current state as a new backup, replaces the data and starts the website again. If anything goes wrong in the database, it stays as it was. Everyone has to sign in again. To undo a restore, restore the backup it made first.

A backup from an older version works, also an inventory or configuration on its own; it is upgraded while restoring. One from a newer version is refused until you update.

## Rebuild on a new server

1. Install Docker and copy the application folder to the server.
2. Put back the server files: `./scripts/restore-server-files.sh server-files-….tar.enc`. Devices then trust the new server without a new certificate.
3. Copy the full backup into the folder from `BACKUP_PATH`.
4. Run `docker compose up -d --build`, wait until `docker compose ps` shows everything healthy, then `./inventoryctl restore` the backup.

Without the server files, run `./scripts/setup.sh` instead of step 2. Everything still comes back, but devices need the new certificate, and with a full backup people who use two-step sign-in must set it up again.

## Practise

Do this rebuild on a spare machine twice a year. A backup you have never restored is only a hope.
