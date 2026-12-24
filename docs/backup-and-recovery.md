# Backup and recovery

## What happens by itself

Every day at 02:00 the scheduler writes one file to `BACKUP_PATH`, such as `inventory-20260101-020000.tar`. It holds the whole database, every photo and file, and a list of checksums. A `.sha256` file is written beside it. Files older than 30 days are deleted, but the newest 7 always stay. You can change the hour and both numbers under Settings.

A missed or failed backup is retried every 30 minutes. `./inventoryctl health` warns when the newest is over 26 hours old.

**Two things to do yourself:**

- Point `BACKUP_PATH` at another disk or a network share. A backup on the same disk doesn't survive that disk. The folder must be writable by user 10001: `sudo chown 10001:10001 /mnt/backups`.
- Keep a copy of the `secrets/` folder and `.env` in a safe place, away from the backups. They aren't in the backup on purpose. Without `field_encryption_key`, everyone with two-step sign-in has to set it up again; nothing else is lost.

## Offline copies

Copy the `.tar` and `.sha256` files to a USB disk, or download them under Administration, Backups. Check a copy with `sha256sum -c inventory-20260101-020000.tar.sha256`. Backups aren't encrypted and contain personal data, so use an encrypted disk and lock it away.

## Restore

```
./inventoryctl backup list
./inventoryctl restore inventory-20260101-020000.tar
```

This stops the website, checks every file in the backup, saves the current state as a new backup, replaces the data and starts the website again. If anything goes wrong in the database, it stays as it was. Everyone has to sign in again. To undo a restore, restore the backup it made first.

A backup from an older version works; it is upgraded while restoring. One from a newer version is refused until you update.

## Rebuild on a new server

1. Install Docker and copy the application folder to the server.
2. Put your saved `secrets/` folder and `.env` in it, then run `./scripts/setup.sh`.
3. Copy the backup into the folder from `BACKUP_PATH`.
4. Run `docker compose up -d --build`, wait until `docker compose ps` shows everything healthy, then restore as above.
5. The new server makes a new certificate authority. Install its root certificate on your devices, or bring your own certificate.

## Practise

Do this rebuild on a spare machine twice a year. A backup you have never restored is only a hope.
