---
generated: true
kind: table
app: inventory
tags: [code/table]
---

# Table Variant

A version of a model, such as the green one. It is called “version” on screen.

Defined in [inventory.models](inventory.models.md), line 487.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `product` | ForeignKey | [Product](Table%20Product.md) | `CASCADE` |
| `name` | CharField |  | `max_length=200` |
| `values` | JSONField |  | `default=dict` |
| `low_stock_at` | PositiveIntegerField |  | `null=True, blank=True` |
| `alert_on` | BooleanField |  | `null=True, blank=True` |
| `is_archived` | BooleanField |  | `default=False` |

## Tables that point here

- [Item](Table%20Item.md), through `variant`
