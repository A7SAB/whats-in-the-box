---
kind: history
date: 2026-12-28
type: fix
version: next
summary: One way to count characters everywhere, and a text that is too long is refused instead of cut off.
tags: [history]
---

# Long texts were cut off

**What was wrong:** limits existed, but were not kept in one way.

- The names of places and new items, the owner in an import and the names on the page “Combine” were cut off at the limit, and saved like that. The browser also drops the end of what is pasted, without a word.
- A description of 4,000 characters with line breaks fitted in the page, but was refused, because the browser sends two characters for each line break.
- An import and the command line accepted a description or notes of any length. Django checks a `TextField` only in forms.
- A saved filter with a long Arabic search was refused with a message about a field that nobody knows.
- A file that is too large was sent completely first.

**What was done:** [core.limits](../code/core.limits.md) says how to count, for every `max_length` at once: Django makes the check itself for each field, so it is changed in one place, when the application starts. Nothing is sliced any more where a name is saved. `Product` and `Item` check their long texts on every way in. In the browser, `app.js` takes over `maxlength`: it shows what is left near the limit, and keeps a text that is too long so that somebody can shorten it. File fields have `data-max-mb`.

**Not changed:** the limits themselves, so nothing that is stored has to change.

**Watch out:** don't write `[:80]` for something that is saved. Leave it whole, and let the field refuse it. A label in the audit log may be shortened, and then ends in “…”.

**See:** [Limits](../../wiki/reference/limits.md), [inventory.arranging](../code/inventory.arranging.md), [inventory.adding](../code/inventory.adding.md), [CSV import and export](../topics/CSV%20import%20and%20export.md), [tests.test_limits](../code/tests.test_limits.md)
