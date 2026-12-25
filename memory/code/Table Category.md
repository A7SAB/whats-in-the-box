---
generated: true
kind: table
app: inventory
tags: [code/table]
---

# Table Category

The top level. It says what people are asked for, and whether things are followed piece by piece.

Defined in [inventory.models](inventory.models.md), line 74.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `name` | CharField |  | `max_length=80` |
| `icon` | CharField |  | `max_length=40, default='package'` |
| `colour` | CharField |  | `max_length=12, default='slate'` |
| `logo` | ForeignKey | [Logo](Table%20Logo.md) | `null=True, blank=True, SET_NULL` |
| `image` | FileField |  | `blank=True` |
| `tracking` | CharField |  | `max_length=10, default=Tracking.COUNTED` |
| `serial_numbers` | CharField |  | `max_length=10, default=Need.HIDDEN` |
| `need_description` | CharField |  | `max_length=10, default=Need.OPTIONAL` |
| `need_manufacturer` | CharField |  | `max_length=10, default=Need.OPTIONAL` |
| `need_model_number` | CharField |  | `max_length=10, default=Need.OPTIONAL` |
| `need_part_number` | CharField |  | `max_length=10, default=Need.OPTIONAL` |
| `is_archived` | BooleanField |  | `default=False` |

## Properties and methods

- `by_piece`: see the code
- `rules`: see the code

## Tables that point here

- [CategoryField](Table%20CategoryField.md), through `category`
- [Product](Table%20Product.md), through `category`
- [Template](Table%20Template.md), through `category`
