---
kind: history
date: 2026-12-25
type: change
version: next
summary: On the page Locations you tick several places, or the items in one, and move, print, archive or delete them together, with Undo.
tags: [history]
---

# Several places at once

**What was wrong:**
- Ticking places only led to labels. Moving five shelves meant editing five forms.
- Every line repeated the whole path and had three links, so it was hard to see what is in what. Shelves ended up inside another shelf by mistake.
- There were two pages to add places, and neither said where the new ones would go.
- Archiving or deleting a cabinet left its boxes active, with the name of a cabinet that was gone.

**What was done:**
- The list is a tree with only the own name of each place. What is ticked can be moved, printed, archived or deleted. **Tick the 5 inside** and Shift save clicks.
- A place opens to show its items, which can be ticked and moved too.
- One page **Add places**, which says what you will get and where. The page and address for numbered places are gone. The command line still has `location add-boxes`.
- If there are items in a place that goes, the question asks where they should go. If there are other places in it, it asks about those first.
- **Undo** for everything but deleting. It puts back exactly what was there, or refuses if something changed meanwhile.
- The mistake with the boxes is solved in the services, so it holds for every way in.

**Why this look:** the owner chose it from a clickable sample. It keeps the look of the application, because earlier a completely new one was turned down.

**Watch out:** a place that was used before can now be deleted if its things have another place. Only what the records still need stays. The audit log keeps the names in either case.

**See:** [Locations](../topics/Locations.md), [Label numbers never change](../decisions/Label%20numbers%20never%20change.md), [inventory.arranging](../code/inventory.arranging.md), [inventory.location_views](../code/inventory.location_views.md), [tests.test_locations_together](../code/tests.test_locations_together.md)
