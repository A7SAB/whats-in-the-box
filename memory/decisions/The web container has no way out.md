---
kind: decision
tags: [decision]
---

# The web container has no way out

**Decision:** the container that people talk to can't reach the internet and can't write backups. It queues work in the database. The scheduler makes backups, the mailer sends email.

**Why:** whoever breaks into the website can't send data out or spoil the backups.

**Watch:** a function that needs the internet, such as a list of packs online, needs a container of its own. See [Containers](../system/Containers.md), [Backups](../system/Backups.md), [Email](../topics/Email.md), [Ideas that were not built](../project/Ideas%20that%20were%20not%20built.md).
