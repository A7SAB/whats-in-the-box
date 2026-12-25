---
kind: project
tags: [project]
---

# Words on screen and in the code

| On screen | In the code | Note |
| --- | --- | --- |
| Model | `Product` | `Model` already means a database table in Django |
| Version, such as “Green” | `Variant` | [Settings of a model](../topics/Settings%20of%20a%20model.md) |
| Settings of this model | a *setup*, in `inventory.setups` | [Settings of a model](../topics/Settings%20of%20a%20model.md) |
| Condition label | an entry in `Product.conditions` | Its id is in `Item.condition` |
| Template | `Template` | Not a page template |
| Piece #2 | `Item` with a `number` | [Category, model, piece](../topics/Category%2C%20model%2C%20piece.md) |
| Counted amount | `Item` without a `number` | [Stock](../topics/Stock.md) |
| Brand | `manufacturer` | `brand` in packs |
| In use, given out | `Loan`, with `for_good` when given out | [Who has what](../topics/Who%20has%20what.md) |
| Owned by | `Item.owner` and `owner_name` | [Personal things](../topics/Personal%20things.md) |
| Shelf, box, drawer, room | `Location` | [Locations](../topics/Locations.md) |
| Permission | `Capability` | [Roles and permissions](../topics/Roles%20and%20permissions.md) |
| Extra detail | `CategoryField`, values in `Item.extra` | [Category, model, piece](../topics/Category%2C%20model%2C%20piece.md) |
| Used up when taken | `Item.is_consumable` | [Stock](../topics/Stock.md) |
| Phone that stays signed in | `Device` | [Remembered phones](../topics/Remembered%20phones.md) |
| Who does something | `Actor` | [Services and the Actor](../system/Services%20and%20the%20Actor.md) |

The folder, the containers and the volumes are called `branch-inventory`, the name from before. See [The old name stays inside](../decisions/The%20old%20name%20stays%20inside.md).
