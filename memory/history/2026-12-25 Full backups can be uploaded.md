---
kind: history
date: 2026-12-25
type: change
version: next
summary: A full backup, also from an older version, can be uploaded and restored in the browser.
tags: [history]
---

# Full backups can be uploaded

**Why it was wanted:** only the two partial backups could be restored in the browser. The full one, which is the one made every night, needed a terminal on the server.

**What was done:** the form on the Backups page takes all three kinds. A full backup is checked, the page says what is in it and whether your own account is, and the scheduler restores it. The site shows a notice meanwhile. The upload may take 10 minutes instead of 1, because full backups are larger.

**Also different, for the command line too:** if the migrations of an old backup fail, the state from before is put back. Jobs and emails that were waiting when the backup was made don't start again.

**Checked with** full backups made by the real versions 1.1.1, 1.3.0 and 1.6.1, uploaded in a browser. Not tried in the containers with Caddy, or with a file near 1 GB.

**Watch out:** a restored database also brings back its queues. See `_after_restore`.

**See:** [Backups](../system/Backups.md), [Full restores in the browser](../decisions/Full%20restores%20in%20the%20browser.md), [core.backups](../code/core.backups.md), [Table RestoreJob](../code/Table%20RestoreJob.md)
