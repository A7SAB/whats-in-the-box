---
generated: true
kind: table
app: inventory
tags: [code/table]
---

# Table Attribute

A fact that people can add to any model, such as “Color”. The name and kind are shared, so that a filter finds
the same thing everywhere. The choices aren't: those are in ProductAttribute.

Defined in [inventory.models](inventory.models.md), line 131.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `label` | CharField |  | `max_length=40` |
| `kind` | CharField |  | `max_length=10, default=Kind.TEXT` |

## Properties and methods

- `key`: Where its values are kept in Item.extra and Variant.values. The details of a category have a bare number.
- `show`: see the code

## Tables that point here

- [ProductAttribute](Table%20ProductAttribute.md), through `attribute`
