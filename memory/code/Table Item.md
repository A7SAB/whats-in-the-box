---
generated: true
kind: table
app: inventory
tags: [code/table]
---

# Table Item

What is really there: one piece with a number of its own, or a counted amount of a model.

The primary key is in printed labels (/i/12-XXXXXXXXXX), so it never changes.

Defined in [inventory.models](inventory.models.md), line 532.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `product` | ForeignKey | [Product](Table%20Product.md) | `PROTECT` |
| `number` | PositiveIntegerField |  | `null=True, blank=True` |
| `variant` | ForeignKey | [Variant](Table%20Variant.md) | `null=True, blank=True, PROTECT` |
| `condition` | CharField |  | `max_length=40, blank=True` |
| `batch` | CharField |  | `max_length=80, blank=True` |
| `expires` | DateField |  | `null=True, blank=True` |
| `checked_at` | DateTimeField |  | `null=True, blank=True` |
| `serial_number` | CharField |  | `max_length=120, blank=True` |
| `groups` | ManyToManyField | [Group](Table%20Group.md) | `blank=True` |
| `description` | TextField |  | `blank=True, max_length=4000` |
| `notes` | TextField |  | `blank=True, max_length=4000` |
| `extra` | JSONField |  | `default=dict, blank=True` |
| `extra_text` | TextField |  | `blank=True` |
| `owner` | ForeignKey | [User](Table%20User.md) | `null=True, blank=True, PROTECT` |
| `owner_name` | CharField |  | `max_length=120, blank=True` |
| `code` | CharField |  | `max_length=12, unique=True, default=new_code` |
| `is_archived` | BooleanField |  | `default=False` |
| `created_at` | DateTimeField |  |  |
| `updated_at` | DateTimeField |  |  |
| `created_by` | ForeignKey | [User](Table%20User.md) | `null=True, blank=True, PROTECT` |
| `updated_by` | ForeignKey | [User](Table%20User.md) | `null=True, blank=True, PROTECT` |
| `version` | PositiveIntegerField |  | `default=1` |

## Properties and methods

- `is_piece`: see the code
- `is_consumable`: Used up when taken, such as cables and pens. Anything else is expected back, and so is what is somebody's own.
- `condition_label`: The dict in product.conditions, or nothing.
- `is_personal`: see the code
- `with_owner`: Somebody's own thing that has no place here and that nobody else has. Uses `open_loans` when it was fetched.
- `is_owner`: Whether this is whose it is: an account, or the name of somebody without one.
- `owned_by`: see the code
- `extra_details`: [(CategoryField or ProductAttribute, value)] for the details that are filled in.
- `shown_details`: see the code

## Tables that point here

- [Attachment](Table%20Attachment.md), through `item`
- [Loan](Table%20Loan.md), through `item`
- [Stock](Table%20Stock.md), through `item`
