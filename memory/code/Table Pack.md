---
generated: true
kind: table
app: inventory
tags: [code/table]
---

# Table Pack

A pack that somebody added: logos, and lists to start from. The ones that come with the app are files.

Defined in [inventory.models](inventory.models.md), line 41.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `slug` | SlugField |  | `max_length=60, unique=True` |
| `name` | CharField |  | `max_length=80` |
| `content` | JSONField |  | `default=dict` |
| `added_at` | DateTimeField |  | `default=timezone.now` |
| `added_by` | ForeignKey | [User](Table%20User.md) | `null=True, blank=True, PROTECT` |

## Tables that point here

- [Logo](Table%20Logo.md), through `pack`
