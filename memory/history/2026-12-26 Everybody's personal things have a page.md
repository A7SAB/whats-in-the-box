---
kind: history
date: 2026-12-26
type: fix
version: next
summary: Administrators and managers have a page with everybody's personal things, person by person.
tags: [history]
---

# Everybody's personal things have a page

**What was wrong:**
- An administrator couldn't find the personal things of others. “My items” has only your own, and no page listed the rest. They were in the catalogue, but one by one between everything else, and behind “Show the records” if the company has the same item.
- The page of an item of which there are only personal ones said “We don't have this”, above the one that is there.
- After an account got another name, searching for the new name didn't find what that person owns, because `owner_name` keeps the old one.

**What was done:**
- The page `personal_things`, for `holders.view` or `holders.manage`. “My items”, “In use” and the page of a user link to it.
- An item with only personal ones has no count at the top. The line that they don't count as stock stays.
- The search also looks at the names of the account of the owner.

**Why not for everybody:** whose a thing is may be known, but a list by person of what they own is about people. It has the same permissions as who has what.

**See:** [Personal things](../topics/Personal%20things.md), [Who has what](../topics/Who%20has%20what.md), [Names of holders are private](../decisions/Names%20of%20holders%20are%20private.md), [inventory.views](../code/inventory.views.md), [inventory.search](../code/inventory.search.md), [tests.test_who_has_what](../code/tests.test_who_has_what.md)
