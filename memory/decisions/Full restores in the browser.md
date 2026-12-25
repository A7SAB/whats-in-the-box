---
kind: decision
tags: [decision]
---

# Full restores in the browser

**Decision:** an administrator can upload a full backup and restore it, without a terminal on the server. It needs all four permissions of the configuration backup, and the password again.

**Why:** the person who looks after the inventory often has no access to the server, and going back to an old backup is when they need help the most.

**What makes it safe enough:**
- The web container still can't write backups. It checks the file and queues a job, as in [The web container has no way out](The%20web%20container%20has%20no%20way%20out.md).
- A dump is a program for `psql`, which can also start other programs. For an uploaded file, `pg_restore --restrict-key` makes `psql` refuse that. Tools without this option stop the restore.
- The user of the database isn't a superuser, so the dump reaches only our own database.
- A safety backup comes first, and comes back by itself if the old data can't be brought to this version.

**The price:** an administrator can replace the [Audit log](../topics/Audit%20log.md) this way. The safety backup on the server still has the old one, and the web container can't delete it.

**Watch:** never run an uploaded file through `psql` without the key. A test in [tests.test_system](../code/tests.test_system.md) puts a command in a dump.

See [Backups](../system/Backups.md), [core.backups](../code/core.backups.md).
