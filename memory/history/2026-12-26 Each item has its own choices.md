---
kind: history
date: 2026-12-26
type: fix
version: next
summary: A detail such as “Type” offers only what was chosen or typed for the same item, and no longer the types of every other item.
tags: [history]
---

# Each item has its own choices

**What was wrong:** somebody added “Type” to a cable, and was offered the types of drill bits and filament as well. A choice that was removed came back.

**Why:** the list of choices was kept in `Attribute`, which exists once for each name. That was on purpose, so that a color was written the same everywhere. But a common name such as “Type” or “Size” means something else for each thing.

**What was done:**
- `choices` moved from `Attribute` to `ProductAttribute`. The name and the kind stay shared, because the filter of the catalogue needs them.
- A template keeps its own choices, as before, and gives them to what is made with it.
- A pack that is shared writes the choices with each model. In a pack, choices of a model go before those for the whole pack.
- Taking a choice out works now, and is in the audit log.

**Old data:** migration 0020 divides each list with `give_own_choices`: a model keeps what it uses and what its template offers. When only one model has the attribute, it keeps everything. The same step runs when an older inventory backup is restored. A choice that was in the list but never used can be gone where several models had the attribute, because nobody can tell whose it was. Values, counts, versions and labels don't change.

**Watch out:** a pack or a template that was saved before this has the mixed list in it, and still gives it. `own_choices.py` is used by a migration, so it must not change later.

**Considered:** a list for each category. Two things in one category can have other types too.

**See:** [Settings of a model](../topics/Settings%20of%20a%20model.md), [inventory.setups](../code/inventory.setups.md), [inventory.own_choices](../code/inventory.own_choices.md), [Table ProductAttribute](../code/Table%20ProductAttribute.md), [tests.test_details](../code/tests.test_details.md)
