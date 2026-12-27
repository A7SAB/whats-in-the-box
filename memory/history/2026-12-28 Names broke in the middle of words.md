---
kind: history
date: 2026-12-28
type: fix
version: next
summary: Names of places and devices break between words again, and combining leaves out a comma at the end.
tags: [history]
---

# Names broke in the middle of words

**What was wrong:** on the page of an item that is counted, a place was shown as “Roboti cs lab”. The catalogue did the same in a window of about 1000 pixels. A word of 80 letters without a space made some pages wider than the screen. Under “Your devices” on a phone, the name of a device stood in a column of single letters. And combining “Gripper finger, small” with “Gripper finger, large” suggested the name “Gripper finger,”.

**Why:** the list of places on that page had the class `places`. The page Locations got the same class later, with a grid that has a narrow first column, and it won. The list of devices put a name, two dates and a button on one line, and only the name could shrink. The names to combine were compared word by word, with the comma as part of the word.

The parts of a place also had to share one line, whatever its width.

**What was done:** the list on the page of an item has its own class, `spots`. In a `tag`, a part that doesn't fit goes on a line of its own, so only a part that is too long by itself breaks. `body` has `overflow-wrap: break-word`, so that no text sticks out. On a phone, a `ledger-3` goes on to a second line when the name gets too little room. Commas at the end of a word don't count when names are compared, and are left out of what is suggested.

**How it was checked:** every name filled to its limit, once with spaces and once as a single word, on 30 pages at 1440, 1000 and 390 pixels. No page is wider than the screen, and no name of ordinary length breaks.

**Watch out:** `app.css` is one file for all pages, so look for a class name before using it for something new. `overflow-wrap: anywhere` hides a column that is too narrow, because nothing sticks out.

**See:** [Themes and page layout](../topics/Themes%20and%20page%20layout.md), [Locations](../topics/Locations.md), [inventory.views](../code/inventory.views.md)
