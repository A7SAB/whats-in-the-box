---
generated: true
kind: table
app: inventory
tags: [code/table]
---

# Table CategoryField

An extra detail of every piece in one category, such as “MAC address” or “Warranty until”.

Defined in [inventory.models](inventory.models.md), line 119.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `category` | ForeignKey | [Category](Table%20Category.md) | `CASCADE` |
| `label` | CharField |  | `max_length=40` |
| `kind` | CharField |  | `max_length=10, default=Kind.TEXT` |
| `required` | BooleanField |  | `default=False` |
| `order` | PositiveSmallIntegerField |  | `default=0` |

## Properties and methods

- `key`: see the code
- `show`: Dates are stored as 2027-03-31 and shown as 31 Mar 2027.
