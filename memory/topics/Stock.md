---
kind: topic
tags: [topic/inventory]
---

# Stock

[Table Stock](../code/Table%20Stock.md) says how many of an item are in one [location](Locations.md). The total is always the sum of these rows, so it can't drift.

- A row with 0 stays. It remembers the usual place.
- The database refuses a quantity below zero.
- Changes lock the item row first, so two people can't both take the last one. A test does this in parallel.
- What is on loan isn't in stock: [taking](Who%20has%20what.md) lowers the stock, putting back raises it.
- [Personal things](Personal%20things.md) never count in totals.
- Low stock is a matter of the model as a whole: `Product.low_stock_at` against what is here.

**Used up or coming back?** `Item.is_consumable` decides: counted, in a category that is only counted, and nobody's own. Taking such a thing only counts down (`take_out`). Everything else asks who and why (`take`).

Functions in [inventory.services](../code/inventory.services.md): `adjust_stock`, `move_stock`, `put_in`, `take_out`, `check_contents`.
