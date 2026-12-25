---
generated: true
kind: table
app: inventory
tags: [code/table]
---

# Table Template

Settings to start a new model from. They are copied, so changing a template leaves what was made with it alone.

Defined in [inventory.models](inventory.models.md), line 164.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `name` | CharField |  | `max_length=160` |
| `category` | ForeignKey | [Category](Table%20Category.md) | `null=True, blank=True, PROTECT` |
| `details` | JSONField |  | `default=dict, blank=True` |
| `setup` | JSONField |  | `default=dict, blank=True` |
| `image` | FileField |  | `blank=True` |
| `is_archived` | BooleanField |  | `default=False` |
| `created_at` | DateTimeField |  | `default=timezone.now` |
| `updated_at` | DateTimeField |  |  |
| `created_by` | ForeignKey | [User](Table%20User.md) | `null=True, blank=True, PROTECT` |
| `updated_by` | ForeignKey | [User](Table%20User.md) | `null=True, blank=True, PROTECT` |
| `version` | PositiveIntegerField |  | `default=1` |

## Tables that point here

- [Product](Table%20Product.md), through `template`
