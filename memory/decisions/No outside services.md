---
kind: decision
tags: [decision]
---

# No outside services

**Decision:** no cloud, no CDN, no message broker, no cache server. One Django application and one database. No internet is needed after the installation.

**Why:** it is for one place, with one small server, and people who don't want to look after five systems. It must work when the internet doesn't.

**Watch:** fonts, icons and codes are made or kept here. A test checks that no page loads anything from outside. Jobs wait in ordinary tables: [Table BackupJob](../code/Table%20BackupJob.md), [Table RestoreJob](../code/Table%20RestoreJob.md), [Table OutgoingEmail](../code/Table%20OutgoingEmail.md).

See [Containers](../system/Containers.md), [The web container has no way out](The%20web%20container%20has%20no%20way%20out.md).
