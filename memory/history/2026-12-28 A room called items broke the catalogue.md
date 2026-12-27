---
kind: history
date: 2026-12-28
type: fix
version: next
summary: The catalogue and the page Packs open, whatever a room, a detail or a manufacturer is called.
tags: [history]
---

# A room called items broke the catalogue

**What was wrong:** a room with the name “items”, in small letters, made the catalogue say “Something went wrong” for everybody. A detail with that name did the same, and so did a manufacturer on the page Packs.

**Why:** the pages went through `rooms.items`, and Django looks for a key with that name before it looks for the method. It is the same mistake as in [the audit log](2026-12-25%20A%20deleted%20group%20broke%20the%20audit%20log.md).

**What was done:** the views give these to the template as lists of pairs.

**Watch out:** `something.items` in a template is only safe when people or records can't choose the keys. The ones that are left have fixed keys, or go through what the browser sent (`request.GET`).

**See:** [Search](../topics/Search.md), [Packs](../topics/Packs.md), [inventory.views](../code/inventory.views.md), [inventory.pack_views](../code/inventory.pack_views.md)
