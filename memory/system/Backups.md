---
kind: system
tags: [system]
---

# Backups

One `.tar` a day, with the whole database, every file and a list of checksums. Code: [core.backups](../code/core.backups.md).

- The browser only asks: it makes a [Table BackupJob](../code/Table%20BackupJob.md), and the scheduler ([core.management.commands.run_scheduler](../code/core.management.commands.run_scheduler.md)) does the work within seconds. See [The web container has no way out](../decisions/The%20web%20container%20has%20no%20way%20out.md).
- A failed or missed run is tried again every 30 minutes.
- Older than 30 days goes, but the newest 7 stay. All are settings.
- A lock in the database keeps two backups or restores apart.
- **Restoring** checks every file, saves the present state first, replaces the database in one transaction, then runs migrations. Everybody signs in again. If the migrations fail, the safety backup is put back.
- A backup from an older version works. One from a newer version is refused.
- **In the browser**, an administrator can upload a `.tar`. The web container checks it (`inspect`), the scheduler restores it. See [Full restores in the browser](../decisions/Full%20restores%20in%20the%20browser.md).
- Meanwhile `ClosedMiddleware` shows a notice instead of every page, as long as the file `incoming/restoring` exists. The command line stops the web container instead.
- `_after_restore` ends what was under way when the backup was made: jobs, uploads and waiting emails. A new kind of queue belongs there too.
- `scripts/backup-server-files.sh` saves `.env`, secrets and certificates, encrypted. They aren't in the daily backup on purpose.

How to use them: [Backup and recovery](../../wiki/server/recovery.md). Smaller ones: [Partial backups and restores](Partial%20backups%20and%20restores.md).
