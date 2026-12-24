---
generated: true
kind: table
app: accounts
tags: [code/table]
---

# Table RecoveryCode

Defined in [accounts.models](accounts.models.md), line 117.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `user` | ForeignKey | [User](Table%20User.md) | `CASCADE` |
| `digest` | CharField |  | `max_length=64` |
| `used_at` | DateTimeField |  | `null=True` |
