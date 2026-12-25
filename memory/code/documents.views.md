---
generated: true
kind: module
app: documents
tags: [code/module]
---

# documents.views

No description in the file. 16 functions and classes.

File: `src/documents/views.py`, 240 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `pick(request)` | The tick boxes in the catalogue end up here, on their way to a report or to labels. |  | 38 |
| `report(request)` | Choose what goes in; see the finished pages beside it. |  | 60 |
| `holders_report(request)` |  |  | 92 |
| `shopping_list(request)` |  |  | 109 |
| `shopping_csv(request)` |  |  | 120 |
| `send(request, pk)` |  |  | 143 |
| `sent(request)` |  |  | 159 |
| `labels(request)` |  |  | 176 |
| `pdf(request, pk)` |  |  | 223 |
| `page(request, pk, number)` |  |  | 234 |

Only used inside: `_numbers`, `_plain`, `_latest`, `_sending`, `_is_temporary`, `_label_address`.


## Connections

- **Uses:** [core.address](core.address.md), [core.models](core.models.md), [core.web](core.web.md), [documents.forms](documents.forms.md), [documents.models](documents.models.md), [documents.paper](documents.paper.md), [documents.render](documents.render.md), [documents.reports](documents.reports.md), [documents.services](documents.services.md), [inventory.models](inventory.models.md), [inventory.search](inventory.search.md), [inventory.views](inventory.views.md)
