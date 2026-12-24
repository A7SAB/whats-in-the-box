---
generated: true
kind: module
app: documents
tags: [code/module]
---

# documents.reports

Working out what goes into a report. The layout itself is in templates/pdf/report.html.

File: `src/documents/reports.py`, 190 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class Section` |  |  | 36 |
| `build(ids, options, actor)` | Sections shaped to their contents: each category gets its own columns, and a column that would be empty for a whole section is left out. | [documents.services](documents.services.md) | 113 |
| `orientation(sections, options)` |  | [documents.services](documents.services.md) | 147 |
| `build_holders(options)` | (number of entries, sections). Personal things of people aren't the company's business unless somebody has them. | [documents.services](documents.services.md) | 162 |

Only used inside: `_text`, `_units`, `_load`, `_split`.


## Connections

- **Uses:** [documents.render](documents.render.md), [inventory.models](inventory.models.md)
- **Used by:** [documents.forms](documents.forms.md), [documents.services](documents.services.md), [documents.views](documents.views.md)
- **Tests that touch it:** [tests.test_documents](tests.test_documents.md)
