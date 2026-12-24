---
generated: true
kind: table
app: core
tags: [code/table]
---

# Table RestoreJob

A partial backup that someone uploaded, checked and perhaps confirmed.

The scheduler carries it out, because only it can save a safety backup first.

Defined in [core.models](core.models.md), line 114.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `kind` | CharField |  | `max_length=10` |
| `status` | CharField |  | `max_length=10, default=Status.CHECKED` |
| `summary` | CharField |  | `max_length=300` |
| `made_at` | DateTimeField |  |  |
| `upload` | CharField |  | `max_length=100, blank=True` |
| `payload` | TextField |  | `blank=True` |
| `requested_by` | ForeignKey | [User](Table%20User.md) | `PROTECT` |
| `created_at` | DateTimeField |  |  |
| `finished_at` | DateTimeField |  | `null=True, blank=True` |
| `safety` | CharField |  | `max_length=120, blank=True` |
| `error` | TextField |  | `blank=True` |
