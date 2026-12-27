---
kind: history
date: 2026-12-28
type: fix
version: next
summary: A backup or pack that is damaged inside its compressed data gets the message about a damaged file.
tags: [history]
---

# A damaged zip gave a general error

**What was wrong:** when a `.zip` inventory backup was damaged on the inside, the browser said “Something went wrong” and the command line showed a traceback. Nothing in the inventory was changed.

**Why:** broken compressed data raises `zlib.error`, which is not one of the errors of `zipfile`. `read_inventory` only caught those.

**What was done:** it catches `zlib.error` too, and what a zip raises when it seems to need a password or an unknown method. Reading a pack had the same gap, and got the same.

**See:** [Partial backups and restores](../system/Partial%20backups%20and%20restores.md), [Packs](../topics/Packs.md), [core.archives](../code/core.archives.md), [inventory.packs](../code/inventory.packs.md)
