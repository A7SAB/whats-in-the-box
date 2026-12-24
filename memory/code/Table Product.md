---
generated: true
kind: table
app: inventory
tags: [code/table]
---

# Table Product

A model: what identical things have in common. “FortiGate 40F” is one, however many there are.

It is called “model” everywhere people can see it. In the code that word already
means a database table.

Defined in [inventory.models](inventory.models.md), line 266.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `category` | ForeignKey | [Category](Table%20Category.md) | `PROTECT` |
| `name` | CharField |  | `max_length=160` |
| `manufacturer` | CharField |  | `max_length=120, blank=True` |
| `model_number` | CharField |  | `max_length=120, blank=True` |
| `part_number` | CharField |  | `max_length=120, blank=True` |
| `unit` | CharField |  | `max_length=20, default='pcs', blank=True` |
| `description` | TextField |  | `blank=True, max_length=4000` |
| `image` | FileField |  | `blank=True` |
| `usual_location` | ForeignKey | [Location](Table%20Location.md) | `null=True, blank=True, SET_NULL` |
| `low_stock_at` | PositiveIntegerField |  | `null=True, blank=True` |
| `next_number` | PositiveIntegerField |  | `default=1` |
| `created_at` | DateTimeField |  | `default=timezone.now` |
| `updated_at` | DateTimeField |  |  |
| `created_by` | ForeignKey | [User](Table%20User.md) | `null=True, blank=True, PROTECT` |
| `updated_by` | ForeignKey | [User](Table%20User.md) | `null=True, blank=True, PROTECT` |
| `version` | PositiveIntegerField |  | `default=1` |

## Tables that point here

- [Item](Table%20Item.md), through `product`
