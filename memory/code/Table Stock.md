---
generated: true
kind: table
app: inventory
tags: [code/table]
---

# Table Stock

How many of an item are at one location. Zero is kept: it remembers the usual place.

Defined in [inventory.models](inventory.models.md), line 629.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `item` | ForeignKey | [Item](Table%20Item.md) | `CASCADE` |
| `location` | ForeignKey | [Location](Table%20Location.md) | `PROTECT` |
| `quantity` | PositiveIntegerField |  | `default=0` |
