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

Defined in [inventory.models](inventory.models.md), line 335.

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
| `template` | ForeignKey | [Template](Table%20Template.md) | `null=True, blank=True, SET_NULL` |
| `locks` | JSONField |  | `default=list, blank=True` |
| `tracking` | CharField |  | `max_length=10, blank=True` |
| `comes_back` | BooleanField |  | `null=True, blank=True` |
| `alert_on` | BooleanField |  | `default=True` |
| `alert_scope` | CharField |  | `max_length=10, default=Scope.TOTAL` |
| `alert_place` | ForeignKey | [Location](Table%20Location.md) | `null=True, blank=True, SET_NULL` |
| `conditions` | JSONField |  | `default=list, blank=True` |
| `batches` | BooleanField |  | `default=False` |
| `expiry_days` | PositiveSmallIntegerField |  | `null=True, blank=True` |
| `check_days` | PositiveSmallIntegerField |  | `null=True, blank=True` |
| `attribute_text` | TextField |  | `blank=True` |
| `next_number` | PositiveIntegerField |  | `default=1` |
| `created_at` | DateTimeField |  | `default=timezone.now` |
| `updated_at` | DateTimeField |  |  |
| `created_by` | ForeignKey | [User](Table%20User.md) | `null=True, blank=True, PROTECT` |
| `updated_by` | ForeignKey | [User](Table%20User.md) | `null=True, blank=True, PROTECT` |
| `version` | PositiveIntegerField |  | `default=1` |

## Properties and methods

- `follow`: One of Follow: its own setting, or else what the category says.
- `by_piece`: see the code
- `by_label`: see the code
- `serial_rule`: Whether pieces are asked for a serial number. A category that only counts has no opinion.
- `own_attributes`: The ProductAttributes that are switched on.
- `piece_fields`: What every piece or amount can say about itself: the details of the category, and its own attributes.
- `condition`: see the code
- `first_condition`: The key of the first condition with this meaning, or nothing.
- `none_text`: What to say when there is none of it: its own label for that, if it has one.

## Tables that point here

- [Item](Table%20Item.md), through `product`
- [ProductAttribute](Table%20ProductAttribute.md), through `product`
- [Variant](Table%20Variant.md), through `product`
