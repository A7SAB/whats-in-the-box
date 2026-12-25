# A backup or restore fails

[Wiki](../README.md) › Troubleshooting

**First the good news:** a failed backup or restore doesn't change your inventory. Everything is checked before something is replaced, and if the replacing itself fails, the database returns to where it was.

This page is for administrators. Some solutions need a terminal on the server.

## Where to look

- **In the browser:** **Administration**, **Backups**. The lists **Latest runs** and **Latest restores** show “Failed:”, with the reason.
- **On the server:** `./inventoryctl health`, and `docker compose logs scheduler --tail 50`.

## No new backup

The newest backup should be from last night. If it is older, `./inventoryctl health` says **WARN**.

| What you see | Cause | What to do |
| --- | --- | --- |
| “Backups folder: folder is not writable” | User 10001 may not write there. Typical after a new disk or network share | `sudo chown 10001:10001 /mnt/backups` |
| “No space left on device” | The disk is full | [Make space](../server/maintenance.md#when-the-disk-gets-full) |
| “Failed: Interrupted by a restart” | The server was restarted in the middle of it | Nothing. It is tried again |
| “Another backup or restore is running.” | Two at the same time | Wait some minutes |
| No entry at all in **Latest runs** | The scheduler isn't running, or automatic backups are turned off | `docker compose ps`, and [Settings](../administration/settings.md#automatic-backups) |
| It waits at “Waiting to start” | The scheduler isn't running | `docker compose up -d` |

After a failure, the server tries again every 30 minutes. When you have solved the cause, you can also select **Back up now**.

> [!WARNING]
> Nobody gets a message when backups fail. Look once a week, or let a [monitoring tool](../server/maintenance.md#is-everything-well) do it.

## The file isn't accepted

You chose a file under **Restore from a file**, and selected **Check the file**.

| Message | Cause | What to do |
| --- | --- | --- |
| Choose a backup file first. | No file was chosen | Choose one |
| This is not an inventory backup, or it is damaged. | Another file, or a download that was cut off | Download it again |
| This file is not a valid backup, or it is damaged. | The same, for a full backup (`.tar`) | Download it again |
| The backup is damaged: … doesn't match its checksum. | The file changed after it was made | Use another copy, or an older backup |
| The passphrase is wrong, or the file is damaged. | Mistyped, or left empty | Try again. The passphrase is the one from the day when the backup was made |
| This file is too large to restore in the browser. Use the command line. | More than 1 GB | Copy it into the backups folder, and use `./inventoryctl restore NAME` for a full backup, or `restore-inventory NAME` for an inventory |
| This backup comes from a newer version of the application. Update first, then restore. | An old version can't read it | [Update](../server/update.md) |
| Only an administrator can restore a configuration. Or: … a full backup. | It contains all accounts | Ask an administrator |
| This backup has no active administrator, so restoring it would lock everyone out. | | Use another file |

### “Something went wrong” while you check a file

If the inside of a `.zip` file is damaged, the application shows the general message “Something went wrong” instead of a helpful one. This is a [known mistake](surprises.md#a-damaged-inventory-backup-gives-a-general-error). Nothing has changed. Download the file again from its original place, or use an older backup.

## The restore fails

| Message | Cause | What to do |
| --- | --- | --- |
| That isn't your password. | It asks for the password of your account, not for the passphrase | Type the one that you sign in with |
| Nothing happens after “Restore started” | It takes some seconds, and longer with many photos | Reload the page. If it stays at “Starting” for minutes, the scheduler isn't running |
| “A backup is being restored” instead of a page | A full backup is replacing everything | Wait. The page tries again by itself. If it stays for more than some minutes, look at `docker compose logs scheduler --tail 50` |
| This backup could not be brought to the present version, so everything was put back as it was. | Something in the old data doesn't fit | Nothing has changed. Tell us in an [issue](https://github.com/A7SAB/whats-in-the-box/issues), without the backup itself |
| pg_restore failed: … `restrict-key` | The program was built with old database tools, which can't read an uploaded file safely | [Update](../server/update.md), or use `./inventoryctl restore NAME` with a backup that you trust |
| The question is gone when you come back | An uploaded file is forgotten after 6 hours | Choose the file again |
| The backup is damaged: … doesn't match its checksum. | The file changed after it was made | Use another copy, or an older backup |
| There is no backup called … | The file isn't in the folder from `BACKUP_PATH`, or the name is different | `./inventoryctl backup list` |

## It worked, but something is missing

| What you miss | Why | What to do |
| --- | --- | --- |
| What people entered today | It is newer than the backup | The state from just before the restore was saved. See **State before it** in the list |
| You restored the inventory, and a user is missing | Accounts are in the other part | Restore the configuration as well |
| You restored the configuration, and accounts are deactivated | They weren't in the file | Activate them under **Users** |
| Two-step sign-in doesn't work any more, on a new server | The server has other keys | Turn it off for these people, and let them set it up again |
| Everybody was signed out | This is intended after a full restore | Sign in again |
| Your password is refused after a full restore | Accounts are as they were when the backup was made | Use the password from that time, or [another way in](cannot-sign-in.md) |

## You have no passphrase

Without it, a configuration backup or the server files can't be opened. There is no back door, also not for the people who made the application.

If the server still runs, make new ones now, with a passphrase that you keep. If it doesn't, you can still [build a new server](../server/recovery.md#without-the-server-files) with only the full backup.
