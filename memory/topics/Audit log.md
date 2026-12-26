---
kind: topic
tags: [topic/people]
---

# Audit log

Everything that people change, with before and after, who, from where and when. `record()` in [audit.log](../code/audit.log.md) writes it, in the same transaction as the change, so a failed change leaves no entry.

- A trigger in the database refuses UPDATE, DELETE and TRUNCATE. Tests that empty tables need `KeepsAuditTrigger` from [tests.helpers](../code/tests.helpers.md).
- An action must be in the [list](../code/Audit%20actions.md), or `record` raises an error. Actions of older versions stay in it, so that old entries can be read.
- Templates read `event.deltas`, never `event.changes.items`: deleting a group writes a change with the name “items”, and Django finds that before the method.
- The page has five sections. [audit.sections](../code/audit.sections.md) says which kind an action is and where it stands. A test fails when a new action has no section. Taking and returning is a section of its own, although its actions begin with `item.`
- The numbers on the sections are counted after the other filters, in one query for each page.
- An unknown name at sign-in is logged as “(unknown account)”, because people sometimes type their password there.
- It has names of holders in it. Give `audit.view` only to people who may know; see [Who has what](Who%20has%20what.md).
- Restoring a partial backup leaves the log alone. A full one replaces it, and the safety backup keeps the log from before.

Table: [Table AuditEvent](../code/Table%20AuditEvent.md). Page: [audit.views](../code/audit.views.md).
