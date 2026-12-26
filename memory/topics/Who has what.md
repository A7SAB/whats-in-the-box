---
kind: topic
tags: [topic/inventory]
---

# Who has what

A [Table Loan](../code/Table%20Loan.md) row says who has something. On screen it is “In use”, or “Given out” when nobody expects it back (`for_good`).

```mermaid
stateDiagram-v2
  [*] --> Out: take
  Out --> Returned: give_back
  Out --> Passed: pass_on, take_over
  Passed --> Out: a new row for the next person
  Out --> Closed: close_entry
```

- **A row ends, it is never deleted**: returned, passed on or closed. A part that comes back splits the row.
- `person` always has the name as text. `holder` is filled as well when that person has an account.
- Taking needs a reason, with one-tap answers. For yourself, or for somebody else, coming back or not.
- Anybody may put back what they find. Passing on is for whoever has it, whoever gave it, or a manager.
- “I have it now” (`take_over`) is for a piece that a colleague handed over: scan its label.
- Closing is for lost or broken things, by a manager. A piece is archived then.
- What is somebody's own has no row while its owner has it, see [Personal things](Personal%20things.md). `source` is empty when somebody got it straight from its owner.
- Late means overdue, or out for more than 30 days without a date. It is on the dashboard.

## Names are private

Always go through `Loan.shown_to(actor)`, or the `holder_of` tag in a template. People with `holders.view` see names, and so does whoever it is about. Others read “someone”. Error messages must hide names too. The item page doesn't say who changed it last when that was somebody taking it. [tests.test_who_has_what](../code/tests.test_who_has_what.md) walks through the pages.

New in 1.6.0; lending began in 1.2.0. Why: [Names of holders are private](../decisions/Names%20of%20holders%20are%20private.md), [Reasons in one tap](../decisions/Reasons%20in%20one%20tap.md). See also [Personal things](Personal%20things.md).
