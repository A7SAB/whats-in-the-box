---
generated: true
kind: module
app: documents
tags: [code/module]
---

# documents.views

No description in the file. 14 functions and classes.

File: `src/documents/views.py`, 214 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `pick(request)` | The tick boxes in the catalogue end up here, on their way to a report or to labels. |  | 36 |
| `report(request)` | Choose what goes in; see the finished pages beside it. |  | 58 |
| `holders_report(request)` |  |  | 90 |
| `send(request, pk)` |  |  | 117 |
| `sent(request)` |  |  | 133 |
| `labels(request)` |  |  | 150 |
| `pdf(request, pk)` |  |  | 197 |
| `page(request, pk, number)` |  |  | 208 |

Only used inside: `_numbers`, `_plain`, `_latest`, `_sending`, `_is_temporary`, `_label_address`.


## Connections

- **Uses:** [core.address](core.address.md), [core.models](core.models.md), [core.web](core.web.md), [documents.forms](documents.forms.md), [documents.models](documents.models.md), [documents.paper](documents.paper.md), [documents.render](documents.render.md), [documents.reports](documents.reports.md), [documents.services](documents.services.md), [inventory.models](inventory.models.md), [inventory.search](inventory.search.md), [inventory.views](inventory.views.md)
