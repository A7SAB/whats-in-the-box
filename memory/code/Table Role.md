---
generated: true
kind: table
app: accounts
tags: [code/table]
---

# Table Role

Defined in [accounts.models](accounts.models.md), line 26.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `name` | CharField |  | `max_length=60` |
| `slug` | SlugField |  | `max_length=70, unique=True` |
| `description` | CharField |  | `max_length=200, blank=True` |
| `is_builtin` | BooleanField |  | `default=False` |
| `capabilities` | ManyToManyField | [Capability](Table%20Capability.md) | `blank=True` |

## Properties and methods

- `is_administrator`: see the code
- `codes`: see the code

## Tables that point here

- [User](Table%20User.md), through `role`
