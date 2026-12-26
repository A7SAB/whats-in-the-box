---
kind: history
date: 2026-12-26
type: change
version: next
summary: What belongs to a person needs no shelf, and they never take it or put it back.
tags: [history]
---

# Your own things stay with you

**What was wrong:** personal things followed the rules for stock. To register a laptop of your own you had to put it on a shelf, then take it, and then it was under “Taken, to put back”, under “My own things” and under “In use”.

**Why:** the owner of the application wants them as a help: people label what is theirs, and an administrator can check what they registered.

**What was done:**
- “Add item” asks **Where is it?** for something personal, with **With its owner** as the usual answer. It then opens the page of that thing, which leads to its label.
- For the owner, taking has no questions and makes no entry. Whoever borrowed it can give it back to them.
- An owner can lend it without a shelf in between, so `Loan.source` can be empty.
- The page of everybody's personal things has the category, the date, **Edit** and what is archived.
- The migration `0020_with_their_owner` closes open entries of people who had their own things. Restoring an older backup does the same, with `end_own_loans`.

**Watch out:** if a manager makes something the company's while its owner has it, it is in no place. Give it a place in the same form.

**See:** [Own things are with their owner](../decisions/Own%20things%20are%20with%20their%20owner.md), [Personal things](../topics/Personal%20things.md), [Everybody's personal things have a page](2026-12-26%20Everybody's%20personal%20things%20have%20a%20page.md), [inventory.own_loans](../code/inventory.own_loans.md), [inventory.services](../code/inventory.services.md)
