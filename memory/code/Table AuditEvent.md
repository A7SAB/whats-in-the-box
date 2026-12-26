---
generated: true
kind: table
app: audit
tags: [code/table]
---

# Table AuditEvent

An append-only record of something that happened.

A database trigger (see migration 0002) rejects UPDATE, DELETE and TRUNCATE,
so entries cannot be changed through the application, the command line or
an ordinary SQL statement.

Defined in [audit.models](audit.models.md), line 5.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `at` | DateTimeField |  |  |
| `actor` | ForeignKey | [User](Table%20User.md) | `null=True, PROTECT` |
| `actor_name` | CharField |  | `max_length=150` |
| `source` | CharField |  | `max_length=10` |
| `ip` | GenericIPAddressField |  | `null=True` |
| `action` | CharField |  | `max_length=40` |
| `object_type` | CharField |  | `max_length=30, blank=True` |
| `object_id` | BigIntegerField |  | `null=True` |
| `object_label` | CharField |  | `max_length=300, blank=True` |
| `changes` | JSONField |  | `default=dict` |
| `note` | CharField |  | `max_length=300, blank=True` |

## Properties and methods

- `action_label`: see the code
- `icon`: The icon of its section, or a plain one for an action that this version doesn't know.
- `deltas`: [(name, before, after)], for the pages.
