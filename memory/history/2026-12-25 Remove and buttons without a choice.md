---
kind: history
date: 2026-12-25
type: fix
version: next
summary: “Remove” takes a row off the form at once, and buttons ask when nothing was ticked or filled in.
tags: [history]
---

# Remove and buttons without a choice

**What was wrong:**
- “Remove” beside a location or a detail of a category was a tick box. The row turned gray and stayed, so several empty rows piled up.
- “Labels for ticked” with nothing ticked showed the labels of last time, or left for the catalogue.
- Other buttons without a choice went to another page or to the top with a message, some with a green check mark, and lost what was typed. “Save serial numbers” said “Saved 0 serial numbers”.

**Why:** the server needs the tick box to know which rows to leave out, and the page showed it as it is. The targets of the labels are kept in the session, and an empty choice looked the same as opening the page again.

**What was done:**
- The script hides the row at once, with the box ticked. A row that was saved leaves a line with “Undo”, because removing it takes stock away. After a mistake elsewhere on the form, removed rows stay away.
- Forms with tick boxes ask beside the button and mark the boxes: places, catalogue, packs, combining, and taking from a box. Forms with a few fields let the browser ask at the field: a pack of your own, configuration backup, restore, temporary password, and the amounts for put and take.
- The form for labels sends `ticked`, so that the server can tell an empty choice from opening the page again.

**Tried and dropped:** taking a removed row out of the page completely. After a mistake elsewhere on the form, the server brought it back empty.

**Watch out:** without JavaScript the tick box is still there, and the server gives the messages. Both ways have to keep working.

**See:** [Themes and page layout](../topics/Themes%20and%20page%20layout.md), [Locations](../topics/Locations.md), [documents.views](../code/documents.views.md), [tests.test_admin_pages](../code/tests.test_admin_pages.md)
