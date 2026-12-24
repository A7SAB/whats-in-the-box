---
generated: true
kind: table
app: core
tags: [code/table]
---

# Table BackupJob

One backup run. The files on disk remain the source of truth.

Defined in [core.models](core.models.md), line 82.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `status` | CharField |  | `max_length=12, default=Status.REQUESTED` |
| `trigger` | CharField |  | `max_length=12` |
| `requested_by` | ForeignKey | [User](Table%20User.md) | `null=True, blank=True, PROTECT` |
| `requested_at` | DateTimeField |  |  |
| `finished_at` | DateTimeField |  | `null=True, blank=True` |
| `filename` | CharField |  | `max_length=120, blank=True` |
| `size` | BigIntegerField |  | `null=True, blank=True` |
| `error` | TextField |  | `blank=True` |
