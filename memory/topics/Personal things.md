---
kind: topic
tags: [topic/inventory]
---

# Personal things

Somebody's own laptop or tool, registered next to the stock.

- `owner_name` is always filled for a personal thing, `owner` as well when that person has an account.
- It isn't in any total or in the count of a model.
- Only the owner or a manager (`holders.manage`) can take, change or delete it: `_check_owner`.
- You can say it is yours **while you register it**. After that only a manager changes the owner, so nobody can claim company equipment.
- Anybody signed in may see whose it is. The page behind a label without an account doesn't show it.
- A label can say “Belongs to …”.

Functions: `set_owner` and `_check_owner` in [inventory.services](../code/inventory.services.md). Related: [Who has what](Who%20has%20what.md), [Stock](Stock.md).
