---
generated: true
kind: table
app: inventory
tags: [code/table]
---

# Table Group

A free collection, such as “Spares” or “New branch kit”. It can hold things from any category.

Defined in [inventory.models](inventory.models.md), line 223.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `name` | CharField |  | `max_length=170` |
| `description` | CharField |  | `max_length=200, blank=True` |
| `is_archived` | BooleanField |  | `default=False` |

## Tables that point here

- [Item](Table%20Item.md), through `groups`
- [SiteSettings](Table%20SiteSettings.md), through `unsorted_group`
