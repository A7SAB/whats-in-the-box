---
kind: decision
tags: [decision]
---

# No default administrator

**Decision:** there is no default username or password. `./inventoryctl create-admin` makes the first account on the server.

**Why:** a known password that nobody changes is the easiest way in. The same goes for secrets: a missing one stops the application.

The sign-in page explains this at the first visit. See [Signing in](../topics/Signing%20in.md), [Command line](../system/Command%20line.md), [Configuration](../system/Configuration.md).
