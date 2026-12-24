---
generated: true
kind: table
app: inventory
tags: [code/table]
---

# Table Logo

A picture in a pack, for categories. It never changes: a newer version of a pack brings a new one.

Defined in [inventory.models](inventory.models.md), line 58.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `pack` | ForeignKey | [Pack](Table%20Pack.md) | `CASCADE` |
| `key` | SlugField |  | `max_length=60` |
| `name` | CharField |  | `max_length=80` |
| `image` | FileField |  |  |

## Tables that point here

- [Category](Table%20Category.md), through `logo`
