---
generated: true
kind: table
app: inventory
tags: [code/table]
---

# Table Loan

Something that a person took or got. While it is out it isn't counted as stock.

An entry is open until the thing is back, goes on to somebody else, or a manager closes it.

Defined in [inventory.models](inventory.models.md), line 690.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `item` | ForeignKey | [Item](Table%20Item.md) | `CASCADE` |
| `quantity` | PositiveIntegerField |  |  |
| `person` | CharField |  | `max_length=120` |
| `holder` | ForeignKey | [User](Table%20User.md) | `null=True, blank=True, PROTECT` |
| `for_good` | BooleanField |  | `default=False` |
| `source` | ForeignKey | [Location](Table%20Location.md) | `null=True, blank=True, PROTECT` |
| `due` | DateField |  | `null=True, blank=True` |
| `note` | CharField |  | `max_length=200, blank=True` |
| `lent_at` | DateTimeField |  |  |
| `lent_by` | ForeignKey | [User](Table%20User.md) | `null=True, blank=True, PROTECT` |
| `returned_at` | DateTimeField |  | `null=True, blank=True` |
| `ended` | CharField |  | `max_length=10, blank=True` |
| `returned_by` | ForeignKey | [User](Table%20User.md) | `null=True, blank=True, PROTECT` |

## Properties and methods

- `held_by`: see the code
- `is_long`: see the code
- `shown_to`: Whether this person may know who has it: with the permission, or because it is about them.
- `is_overdue`: see the code
