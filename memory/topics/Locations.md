---
kind: topic
tags: [topic/inventory]
---

# Locations

Three levels, and only the first is needed: a room, a cabinet or shelf in it, and a box, drawer or shelf in that. “Server Room, Cabinet 2, Drawer 3”.

- [Table Location](../code/Table%20Location.md) has `room`, `cabinet` and `spot`. **A cabinet itself is a spot in a room**; `cabinet` is only filled for what is inside one. `Location.tidy` makes sure of that, so a cabinet exists once, however it is typed.
- The id is the number on the label. See [Label numbers never change](../decisions/Label%20numbers%20never%20change.md).
- Renaming a room or a cabinet moves everything in it along (`_rename_inside`).
- A box without a name is called after its number: “Box 14”.
- `add_numbered` makes up to 60 at once.
- Each has a random `code` for its label. See [QR labels and scanning](QR%20labels%20and%20scanning.md).
- **Several at once:** [inventory.arranging](../code/inventory.arranging.md) moves, archives, restores and deletes what is ticked, everything or nothing. It returns what `undo` needs, and the session keeps that for ten minutes. Undo stops if anything changed meanwhile.
- **A place with others in it can't go.** `_nothing_inside` in the services checks that for every way in. The page asks: those too, or move them first.
- **Deleting** drops the records with quantity 0 of things that have another place by then. If it was borrowed from, or is the only place an item ever had, the place stays: `kept_for_records`.
- Only the names say what is in what. So a room or cabinet can be on the page without a record, number or label: `Node.place` is empty then, and the list offers “Add label”.
- The page is [inventory.location_views](../code/inventory.location_views.md). Its questions are pages of their own. `data-in-dialog` in `app.js` shows the part with `data-ask-body` on top of the list; without JavaScript the page opens.
- Lists put Box 9 before Box 10: [inventory.places](../code/inventory.places.md).

Three levels came with 1.5.0. Tests: [tests.test_locations_together](../code/tests.test_locations_together.md), [tests.test_places_and_address](../code/tests.test_places_and_address.md).
