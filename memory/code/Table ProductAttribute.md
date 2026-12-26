---
generated: true
kind: table
app: inventory
tags: [code/table]
---

# Table ProductAttribute

An attribute that one model uses.

Defined in [inventory.models](inventory.models.md), line 448.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `product` | ForeignKey | [Product](Table%20Product.md) | `CASCADE` |
| `attribute` | ForeignKey | [Attribute](Table%20Attribute.md) | `PROTECT` |
| `level` | CharField |  | `max_length=10, default=Level.ITEM` |
| `value` | CharField |  | `max_length=200, blank=True` |
| `required` | BooleanField |  | `default=False` |
| `warn_days` | PositiveSmallIntegerField |  | `null=True, blank=True` |
| `is_off` | BooleanField |  | `default=False` |
| `order` | PositiveSmallIntegerField |  | `default=0` |
| `choices` | JSONField |  | `default=list, blank=True` |

## Properties and methods

- `show`: see the code
- `shown`: see the code
