---
generated: true
kind: table
app: accounts
tags: [code/table]
---

# Table Capability

Defined in [accounts.models](accounts.models.md), line 13.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `code` | CharField |  | `max_length=40` |
| `area` | CharField |  | `max_length=40` |
| `label` | CharField |  | `max_length=120` |
| `order` | PositiveSmallIntegerField |  | `default=0` |

## Tables that point here

- [Role](Table%20Role.md), through `capabilities`
- [User](Table%20User.md), through `extra_capabilities`
