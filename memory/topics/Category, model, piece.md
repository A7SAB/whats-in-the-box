---
kind: topic
tags: [topic/inventory]
---

# Category, model, piece

```
Category    Firewalls         what to ask for, and how things are followed
  Model     FortiGate 40F     what is the same for all of them
    Piece   #1  serial …      Shelf A2
    Piece   #2  no serial     Box 7
```

- A **category** decides which details are asked for (don't ask, optional, required) and, for models that don't say it themselves, whether its things are followed *piece by piece* or *only counted*. It can also have extra details of its own, such as “Warranty until”.
- A **model** holds what identical things share: name, brand, model and part number, unit, photo, usual place, low-stock level. Two models can't have the same category, name, brand, numbers and unit.
- A **version** is one kind of a model, such as the green one, with a count of its own. Most models have none.
- An **item** is what is really there: one piece with a number, or one counted amount: of a version, a condition and a batch, if the model has those. See [Settings of a model](Settings%20of%20a%20model.md).

## Good to know

- Piece numbers come from `Product.next_number`, which only goes up. #2 never becomes another piece.
- A piece exists once: in one place, or with one person. `_check_single` in the services guards that.
- A serial number is unique among pieces, ignoring capitals. A lock in the database makes two people who add the same one take turns.
- A rule that is made later doesn't block old items: what was empty may stay empty. See `_missing`.
- When a model moves to another category, extra details with the same name go along. The rest is written into the notes, so nothing is lost.
- “Split into pieces” turns a counted amount into pieces. The old record becomes the first piece, so its label keeps working. If some are lent, it stays until they are back.
- Deleting the last piece leaves the model. Deleting a counted amount removes its model too, if nothing else is in it.
- `version` goes up with every change, so two people who edit the same thing find out.

Why: [Models above items](../decisions/Models%20above%20items.md), [Only the name is required](../decisions/Only%20the%20name%20is%20required.md).

Tables: [Table Category](../code/Table%20Category.md), [Table CategoryField](../code/Table%20CategoryField.md), [Table Product](../code/Table%20Product.md), [Table Item](../code/Table%20Item.md). Code: [inventory.services](../code/inventory.services.md), [inventory.forms](../code/inventory.forms.md). Tests: [tests.test_models_and_loans](../code/tests.test_models_and_loans.md).
