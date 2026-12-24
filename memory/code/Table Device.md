---
generated: true
kind: table
app: accounts
tags: [code/table]
---

# Table Device

A phone or computer that stays signed in.

The cookie holds "id:token"; only a hash of the token is stored. The token
changes each time it is used, so a copied cookie is noticed: whichever copy
is used second no longer matches, and the device is signed out.

Defined in [accounts.models](accounts.models.md), line 129.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `user` | ForeignKey | [User](Table%20User.md) | `CASCADE` |
| `label` | CharField |  | `max_length=80` |
| `digest` | CharField |  | `max_length=64` |
| `previous_digest` | CharField |  | `max_length=64, blank=True` |
| `rotated_at` | DateTimeField |  |  |
| `created_at` | DateTimeField |  |  |
| `expires_at` | DateTimeField |  |  |
