---
kind: history
date: 2026-12-25
type: change
version: next
summary: The audit log is divided into five sections, with a heading for each day and a filter for one person.
tags: [history]
---

# The audit log has sections

**What was wrong:** everything stood in one long list, with a list of nineteen kinds to filter by. Packs, templates, versions and attributes were in none of them, so they could only be found by searching.

**What was done:**
- Five sections with their number of entries: items and stock, taken and returned, places and lists, people and sign-in, system and reports. The numbers follow the search and the other filters.
- **Kind** offers only the kinds of the chosen section. Old addresses with only a kind still work.
- A heading for each day, so a row only has the time. A new filter for one person, or for the server itself.
- More than four changes in one entry are folded after the third. A field that was empty and stays empty isn't shown as “removed” any more.
- The histories on the pages of items and models look as before.

**Watch out:** a new action needs a section. `test_every_action_has_a_section` checks it.

**See:** [Audit log](../topics/Audit%20log.md), [audit.sections](../code/audit.sections.md), [audit.views](../code/audit.views.md), [the crash before it](2026-12-25%20A%20deleted%20group%20broke%20the%20audit%20log.md)
