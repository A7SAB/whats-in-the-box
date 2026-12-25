---
kind: topic
tags: [topic/inventory]
---

# Search

[inventory.search](../code/inventory.search.md) finds things for the catalogue, the scan page, reports and the command line.

- Every word must match somewhere: name, brand, numbers, category, serial number, extra details, attributes, version, batch, notes, owner, place or group. At most 8 words count.
- All filters can be combined, and each must hold.
- `find_items` gives pieces and amounts. `find_models` gives one row for each model, with totals of what matches and of everything.
- `find_models` leaves out models that nothing was ever added to, unless `with_new=True`.
- Given-out things are hidden, unless asked for.
- Trigram indexes in PostgreSQL make “contains” fast.
- “Missing serial number” only looks where there should be one.

Searching for the name of a holder gives nothing away; a test checks that. See [Who has what](Who%20has%20what.md).
