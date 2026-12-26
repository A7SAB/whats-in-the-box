---
generated: true
kind: table
app: inventory
tags: [code/table]
---

# Table CategoryField

An extra detail of every piece in one category, such as “MAC address” or “Warranty until”.

Defined in [inventory.models](inventory.models.md), line 190.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `category` | ForeignKey | [Category](Table%20Category.md) | `CASCADE` |
| `label` | CharField |  | `max_length=40` |
| `kind` | CharField |  | `max_length=10, default=Kind.TEXT` |
| `required` | BooleanField |  | `default=False` |
| `warn_days` | PositiveSmallIntegerField |  | `null=True, blank=True` |
| `order` | PositiveSmallIntegerField |  | `default=0` |

## Properties and methods

- `key`: see the code
- `show`: see the code
