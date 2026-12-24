---
generated: true
kind: table
app: documents
tags: [code/table]
---

# Table Document

A finished PDF, kept for a day so that preview, print and email all use the same file.

Defined in [documents.models](documents.models.md), line 7.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `id` | UUIDField |  | `default=uuid.uuid4` |
| `user` | ForeignKey | [User](Table%20User.md) | `CASCADE` |
| `kind` | CharField |  | `max_length=10` |
| `title` | CharField |  | `max_length=120` |
| `pdf` | BinaryField |  |  |
| `pages` | PositiveIntegerField |  |  |
| `count` | PositiveIntegerField |  |  |
| `created_at` | DateTimeField |  |  |

## Properties and methods

- `page_numbers`: The pages shown in the preview.
