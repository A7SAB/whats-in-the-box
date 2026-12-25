# Looking after the server

[Wiki](../README.md) › Administration

For whoever has access to the server itself. Run these commands in the installation folder, often `/opt/whats-in-the-box`.

## Now and then

| How often | What | Command |
| --- | --- | --- |
| Weekly | Is everything well? | `./inventoryctl health` and `docker compose ps` |
| Monthly | Look for known security problems | `./scripts/security-check.sh` |
| When there is a new version | Update | `git pull`, then `./scripts/update.sh` |
| After changing `.env` | Save the server's files | `./scripts/backup-server-files.sh` |
| Twice a year | Try a restore on a spare machine | See [Backup and recovery](../../docs/backup-and-recovery.md#rebuild-on-a-new-server) |

`update.sh` makes a full backup before it changes anything. [What changed in each version](../../CHANGELOG.md) is worth reading first.

**Never add `-v` to `docker compose down`.** That deletes the database.

## An administrator is locked out

```
./inventoryctl user reset-password yourname
./inventoryctl user reset-2fa yourname
```

## Coming from version 1.3 or older?

The update to 1.4 sorted everything into models. Nothing was added up or dropped, and addresses and printed labels stayed the same.

- Items with the same category, name, brand, numbers and unit came under one model. Each combination is in the audit log, as “Upgrade to 1.4”.
- An item with a serial number became a piece. Any other item stayed one record with its amount. Use [Split into pieces](../inventory/quantities-and-moving.md#split-an-amount-into-pieces) where you want more.
- Object types are gone. Their extra details moved to the categories that used them.
- Groups are no longer part of a category. Where two categories had a group with the same name, they are now called, for example, “Switches – Spares”. Rename them as you like.
- Serial numbers such as “n/a” were kept. Filter by brand or category to find and clear them.

After the update to 1.6, check under [Categories](categories.md#how-things-are-followed) that things people bring back are followed piece by piece. Roles that could read the audit log also got “See who has what”, because the names are in there.

## The technical guides

- [Install it](../../README.md#install), also on [Proxmox](../../docs/proxmox.md)
- [Command line](../../docs/cli.md): every command
- [Backup and recovery](../../docs/backup-and-recovery.md)
- [Names instead of IP addresses](../../docs/network.md)
- [Security](../../docs/security.md)
- [Architecture](../../docs/architecture.md) and [decisions behind the code](../../docs/decisions.md)
