---
kind: history
date: 2026-12-25
type: fix
version: next
summary: The audit log opens again after a group was deleted.
tags: [history]
---

# A deleted group broke the audit log

**What was wrong:** after somebody deleted a group, the page Audit log only said “Something went wrong”. It stayed like that until 50 newer entries had pushed the deletion to the second page, which then broke instead.

**Why:** deleting a group records how many items were in it, as a change with the name “items”. The page went through `changes.items`, and Django looks for a key with that name before it looks for the method. The number was then read as a list of pairs.

**What was done:** the page reads `AuditEvent.deltas`, which is made in Python. The entries themselves can't be corrected, because the log only grows, so the page has to be able to show every form. A value that isn't a pair is shown as it is.

**Watch out:** `something.items` in a template is only safe when people or records can't choose the keys.

**See:** [Audit log](../topics/Audit%20log.md), [Groups and saved filters](../topics/Groups%20and%20saved%20filters.md), [audit.models](../code/audit.models.md)
