---
generated: true
kind: module
app: documents
tags: [code/module]
---

# documents.services

Making documents and sending them.

File: `src/documents/services.py`, 246 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `make_report(actor, ids, options)` |  | [documents.views](documents.views.md) | 35 |
| `make_holders_report(actor, options)` | Who has what. Only for people who may know, whatever else they may do with reports. | [documents.views](documents.views.md) | 51 |
| `make_shopping_list(actor)` | What to buy, with a box to tick for each. | [documents.views](documents.views.md) | 75 |
| `write_shopping_csv(actor, stream)` |  | [documents.views](documents.views.md) | 91 |
| `make_labels(actor, targets, options, base_url)` | Labels for items and places at an exact size, as many to a sheet as fit. | [documents.views](documents.views.md) | 126 |
| `file_name(document)` |  | [documents.views](documents.views.md) | 197 |
| `clean_recipients(text)` |  |  | 207 |
| `queue_email(actor, document, *, to, subject, body)` |  | [documents.views](documents.views.md) | 225 |
| `purge()` |  | [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md) | 244 |

Only used inside: `_store`, `_shopping`, `_place_label`, `_item_label`, `_strips`, `_same_size`, `_allowed_domains`.


## Connections

- **Uses:** [audit.log](audit.log.md), [core.models](core.models.md), [documents.models](documents.models.md), [documents.paper](documents.paper.md), [documents.render](documents.render.md), [documents.reports](documents.reports.md), [inventory.attention](inventory.attention.md), [inventory.csv_io](inventory.csv_io.md), [inventory.models](inventory.models.md)
- **Used by:** [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [documents.views](documents.views.md)
- **Tests that touch it:** [tests.test_attention](tests.test_attention.md), [tests.test_documents](tests.test_documents.md), [tests.test_labels_in_public](tests.test_labels_in_public.md)
