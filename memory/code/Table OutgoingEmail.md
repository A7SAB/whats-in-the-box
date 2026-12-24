---
generated: true
kind: table
app: documents
tags: [code/table]
---

# Table OutgoingEmail

An email waiting for the mail container, which is the only one that can reach a mail server.

Defined in [documents.models](documents.models.md), line 31.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `requested_by` | ForeignKey | [User](Table%20User.md) | `PROTECT` |
| `to` | JSONField |  |  |
| `reply_to` | EmailField |  | `blank=True` |
| `subject` | CharField |  | `max_length=150` |
| `body` | TextField |  | `max_length=4000` |
| `filename` | CharField |  | `max_length=140` |
| `pdf` | BinaryField |  | `null=True, blank=True` |
| `status` | CharField |  | `max_length=10, default=Status.WAITING` |
| `attempts` | PositiveSmallIntegerField |  | `default=0` |
| `next_try` | DateTimeField |  |  |
| `error` | CharField |  | `max_length=300, blank=True` |
| `created_at` | DateTimeField |  |  |
| `sent_at` | DateTimeField |  | `null=True, blank=True` |
