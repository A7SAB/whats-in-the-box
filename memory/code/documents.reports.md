---
generated: true
kind: module
app: documents
tags: [code/module]
---

# documents.reports

Working out what goes into a report. The layout itself is in templates/pdf/report.html.

File: `src/documents/reports.py`, 254 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class Section` |  |  | 39 |
| `build(ids, options, actor)` | Sections shaped to their contents: each category gets its own columns, and a column that would be empty for a whole section is left out. | [documents.services](documents.services.md) | 148 |
| `orientation(sections, options)` |  | [documents.services](documents.services.md) | 182 |
| `build_holders(options)` | (number of entries, sections). Personal things of people aren't the company's business unless somebody has them. | [documents.services](documents.services.md) | 197 |
| `shopping_rows(alerts)` | [(what, {key of SHOPPING: text})] | [documents.services](documents.services.md) | 234 |
| `build_shopping(alerts)` | One section for the same layout as the other reports. | [documents.services](documents.services.md) | 247 |

Only used inside: `_text`, `_details`, `_own_columns`, `_units`, `_load`, `_split`.


## Connections

- **Uses:** [documents.render](documents.render.md), [inventory.models](inventory.models.md), [inventory.search](inventory.search.md)
- **Used by:** [documents.forms](documents.forms.md), [documents.services](documents.services.md), [documents.views](documents.views.md)
- **Tests that touch it:** [tests.test_attention](tests.test_attention.md), [tests.test_documents](tests.test_documents.md)
