# Maintain the server

[Wiki](../README.md) › Run the server

The inventory looks after itself, mostly. This page has the few things that a person has to do, how often, and how to recognise trouble early.

All commands run in the folder of the application, normally `/opt/whats-in-the-box`.

## A calendar

| When | What | How |
| --- | --- | --- |
| **Once, after the installation** | Put backups on another disk | [Below](#put-backups-on-another-disk) |
| **Once, and after each change to `.env`** | Save the server's own files | [Below](#save-the-servers-own-files) |
| **Each week** | Is everything well? | `./inventoryctl health` |
| **Each month** | Install the updates of the operating system | `sudo apt update && sudo apt upgrade` |
| **Each month** | Look for known security problems | `./scripts/security-check.sh` |
| **When there is a new version** | [Update](update.md) | `git pull`, then `./scripts/update.sh` |
| **Twice a year** | Practise a restore on another machine | [Practise](recovery.md#practise) |

## Is everything well?

```
./inventoryctl health
```

```
STATUS  CHECK           DETAIL
OK      Database        PostgreSQL 17.6
OK      Migrations      up to date
OK      Attachments     71% of the disk is free
OK      Backups folder  88% of the disk is free
WARN    Latest backup   inventory-20260101-020000.tar, 31 hours old
```

| Status | Meaning |
| --- | --- |
| **OK** | Nothing to do |
| **WARN** | It works, but look at it soon: the newest backup is older than 26 hours, or less than 10 % of the disk is free |
| **FAIL** | Something is broken. The command also ends with an error, and says “Something needs attention.” |

**Let a monitoring tool do this.** The command returns 1 if something failed, and 0 otherwise. A warning also returns 0. For example, this line for `cron` writes to the system log when something is broken:

```
0 8 * * * cd /opt/whats-in-the-box && ./inventoryctl health >/dev/null || logger -p user.err "The inventory needs attention"
```

## Put backups on another disk

The server makes a [full backup](../administration/backups.md) each night, and writes it to the folder in `BACKUP_PATH`. After the installation, this is a folder on the same disk as everything else.

1. Connect the second disk or the network share, for example at `/mnt/backups`. Make sure that it is connected again after a restart, with a line in `/etc/fstab`.
2. Allow the application to write there. It works as user number 10001:

    ```
    sudo chown 10001:10001 /mnt/backups
    ```

3. In `.env`, set `BACKUP_PATH=/mnt/backups`.
4. Copy the old backups, if you want to keep them.
5. Apply it, and test it:

```
docker compose up -d
./inventoryctl backup create
ls -l /mnt/backups
```

> [!WARNING]
> If a network share isn't connected when the server starts, the folder `/mnt/backups` is there, but empty, and on the wrong disk. Backups then seem to work. Run `df -h /mnt/backups` after a restart. It must show the share or the second disk, and not the disk of the system.

## Save the server's own files

The nightly backup deliberately doesn't contain the configuration, the secret keys or the certificate authority. If somebody steals a backup, they don't have the keys too. So save these separately:

```
./scripts/backup-server-files.sh
```

It asks for a passphrase, and writes a file such as `server-files-20260101-120000.tar.enc` next to the backups.

1. Write down the passphrase, and keep it in a password manager or a safe.
2. Copy the file to somewhere else, such as a USB stick in a drawer.
3. Repeat this after each change to `.env`, to `secrets/` or to `certs/`.

> [!CAUTION]
> Without this file, you can still restore the inventory on a new server. But everybody has to install a new certificate, and everybody with two-step sign-in has to set it up again. Without the passphrase, the file is worthless.

## Read the logs

Each container has its own log:

```
docker compose logs web --tail 100
docker compose logs scheduler --since 24h
docker compose logs -f proxy
```

| Container | What you find there |
| --- | --- |
| `web` | Errors in the application. If somebody saw “Something went wrong”, the details are here |
| `scheduler` | Backups, restores and housekeeping |
| `proxy` | Each request, with the address of the device |
| `migrate` | Changes to the database during the last start |
| `mailer` | Emails, if [email is set up](email.md) |
| `db` | Messages of the database |

Docker keeps up to 50 MB for each container, and deletes the oldest lines by itself.

## Start, stop and restart

| Command | What it does |
| --- | --- |
| `docker compose ps` | Shows what is running |
| `docker compose stop` | Stops everything. Your data stays |
| `docker compose up -d` | Starts everything, and applies changes in `.env` |
| `docker compose restart web` | Restarts one container. It does **not** apply changes in `.env` |
| `docker compose down` | Stops everything, and removes the containers. Your data stays |

> [!CAUTION]
> **Never add `-v` to `docker compose down`.** The `-v` also deletes the volumes. The database, all photos and the certificate authority are gone at once, without a question.

After a restart of the server, everything starts by itself.

## When the disk gets full

Photos and backups need the most space. `./inventoryctl health` warns when less than 10 % is free.

1. **Old builds.** Each update leaves the previous version behind. `docker image prune -a` removes all images that no container on this server uses, and `docker builder prune` clears the cache of builds.
2. **Backups.** Keep fewer: change **Delete backups older than this many days** under [Settings](../administration/settings.md#automatic-backups).
3. **Photos.** Photos of 1 MB look the same on a screen as those of 10 MB. You can lower `MAX_UPLOAD_MB` in `.env`.

> [!CAUTION]
> Don't use `docker volume prune` or `docker system prune --volumes` to make space. They can delete the database if the application isn't running at that moment.

## What the server does by itself

- A full backup each night, and a new attempt every 30 minutes if it fails
- Deletes old backups, but always keeps the newest 7
- Clears away finished reports after a day, ended sessions, and uploaded backups that nobody confirmed within 6 hours
- Makes and renews its own certificate, unless you use your own
- Restarts a container that stops unexpectedly
