---
generated: true
kind: table
app: inventory
tags: [code/table]
---

# Table SavedFilter

A combination of catalogue filters that someone uses often. Only they see it.

Defined in [inventory.models](inventory.models.md), line 746.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `user` | ForeignKey | [User](Table%20User.md) | `CASCADE` |
| `name` | CharField |  | `max_length=60` |
| `query` | CharField |  | `max_length=600` |
