---
generated: true
kind: table
app: accounts
tags: [code/table]
---

# Table LoginThrottle

Attempt counters, kept in the database so all workers share them.

Defined in [accounts.models](accounts.models.md), line 152.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `key` | CharField |  | `max_length=64` |
| `attempts` | PositiveIntegerField |  | `default=0` |
| `window_started` | DateTimeField |  |  |
| `locked_until` | DateTimeField |  | `null=True` |
