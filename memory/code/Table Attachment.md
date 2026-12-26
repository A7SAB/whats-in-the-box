---
generated: true
kind: table
app: inventory
tags: [code/table]
---

# Table Attachment

Defined in [inventory.models](inventory.models.md), line 635.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `item` | ForeignKey | [Item](Table%20Item.md) | `CASCADE` |
| `file` | FileField |  |  |
| `name` | CharField |  | `max_length=160` |
| `content_type` | CharField |  | `max_length=60` |
| `size` | PositiveIntegerField |  |  |
| `created_at` | DateTimeField |  |  |
| `created_by` | ForeignKey | [User](Table%20User.md) | `null=True, blank=True, PROTECT` |

## Properties and methods

- `is_image`: see the code
