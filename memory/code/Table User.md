---
generated: true
kind: table
app: accounts
tags: [code/table]
---

# Table User

Defined in [accounts.models](accounts.models.md), line 55.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `username` | CharField |  | `max_length=60` |
| `email` | EmailField |  | `blank=True` |
| `full_name` | CharField |  | `max_length=120, blank=True` |
| `role` | ForeignKey | [Role](Table%20Role.md) | `PROTECT` |
| `extra_capabilities` | ManyToManyField | [Capability](Table%20Capability.md) | `blank=True` |
| `is_active` | BooleanField |  | `default=True` |
| `must_change_password` | BooleanField |  | `default=False` |
| `created_at` | DateTimeField |  | `default=timezone.now` |
| `totp_secret` | TextField |  | `blank=True` |
| `totp_enabled` | BooleanField |  | `default=False` |
| `totp_last_step` | BigIntegerField |  | `default=0` |
| `theme` | CharField |  | `max_length=20, blank=True` |
| `mode` | CharField |  | `max_length=10, blank=True` |
| `font` | CharField |  | `max_length=20, blank=True` |
| `text_size` | CharField |  | `max_length=10, blank=True` |
| `density` | CharField |  | `max_length=12, blank=True` |

## Properties and methods

- `display_name`: see the code
- `capabilities`: see the code
- `can`: see the code
- `is_administrator`: see the code
- `has_administrative_access`: see the code

## Tables that point here

- [Attachment](Table%20Attachment.md), through `created_by`
- [AuditEvent](Table%20AuditEvent.md), through `actor`
- [BackupJob](Table%20BackupJob.md), through `requested_by`
- [Device](Table%20Device.md), through `user`
- [Document](Table%20Document.md), through `user`
- [Item](Table%20Item.md), through `created_by`
- [Item](Table%20Item.md), through `owner`
- [Item](Table%20Item.md), through `updated_by`
- [Loan](Table%20Loan.md), through `holder`
- [Loan](Table%20Loan.md), through `lent_by`
- [Loan](Table%20Loan.md), through `returned_by`
- [Location](Table%20Location.md), through `checked_by`
- [OutgoingEmail](Table%20OutgoingEmail.md), through `requested_by`
- [Pack](Table%20Pack.md), through `added_by`
- [Product](Table%20Product.md), through `created_by`
- [Product](Table%20Product.md), through `updated_by`
- [RecoveryCode](Table%20RecoveryCode.md), through `user`
- [RestoreJob](Table%20RestoreJob.md), through `requested_by`
- [SavedFilter](Table%20SavedFilter.md), through `user`
- [Template](Table%20Template.md), through `created_by`
- [Template](Table%20Template.md), through `updated_by`
