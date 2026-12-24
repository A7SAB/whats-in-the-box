---
generated: true
kind: module
app: documents
tags: [code/module]
---

# documents.services

Making documents and sending them.

File: `src/documents/services.py`, 205 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `make_report(actor, ids, options)` |  | [documents.views](documents.views.md) | 32 |
| `make_holders_report(actor, options)` | Who has what. Only for people who may know, whatever else they may do with reports. | [documents.views](documents.views.md) | 48 |
| `make_labels(actor, targets, options, base_url)` | Labels for items and places at an exact size, as many to a sheet as fit. | [documents.views](documents.views.md) | 85 |
| `file_name(document)` |  | [documents.views](documents.views.md) | 156 |
| `clean_recipients(text)` |  |  | 166 |
| `queue_email(actor, document, *, to, subject, body)` |  | [documents.views](documents.views.md) | 184 |
| `purge()` |  | [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md) | 203 |

Only used inside: `_store`, `_place_label`, `_item_label`, `_strips`, `_same_size`, `_allowed_domains`.


## Connections

- **Uses:** [audit.log](audit.log.md), [core.models](core.models.md), [documents.models](documents.models.md), [documents.paper](documents.paper.md), [documents.render](documents.render.md), [documents.reports](documents.reports.md), [inventory.models](inventory.models.md)
- **Used by:** [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [documents.views](documents.views.md)
- **Tests that touch it:** [tests.test_documents](tests.test_documents.md), [tests.test_labels_in_public](tests.test_labels_in_public.md)
