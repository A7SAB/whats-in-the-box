---
kind: topic
tags: [topic/inventory]
---

# Personal things

Somebody's own laptop or tool, registered next to the stock. It is there to help people: they get a label with their name on it, and administrators can look at what they registered and correct it.

- `owner_name` is always filled for a personal thing, `owner` as well when that person has an account.
- **It is with its owner** unless it has a place or somebody else has it: `Item.with_owner`. That is worked out, not stored, so adding one needs no place (`add_items(with_owner=True)`).
- **Nobody borrows their own things.** `take` and `pass_on` for the owner only move it, and give back a `Loan` that isn't saved. A borrower gives it back with `back_to_owner`. A loan straight from the owner has no `source`.
- It isn't in any total or in the count of a model.
- Only the owner or a manager (`holders.manage`) can take, change or delete it: `_check_owner`.
- You can say it is yours **while you register it**. After that only a manager changes the owner, so nobody can claim company equipment.
- `personal_things` lists them all, person by person, for who has `holders.view` or `holders.manage`. “My items” links to it, and so do “In use” and the page of a user. “My items” itself only has your own.
- Anybody signed in may see whose it is, on the item and in the catalogue, but gets no list by person. The page behind a label without an account doesn't show it.
- A label can say “Belongs to …”.

- `owner_name` stays what it was when the account gets another name, so [Search](Search.md) looks at the account as well. Show `owned_by`, not `owner_name`.

Functions: `set_owner` and `_check_owner` in [inventory.services](../code/inventory.services.md). Related: [Who has what](Who%20has%20what.md), [Stock](Stock.md).
