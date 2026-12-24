---
generated: true
kind: module
app: documents
tags: [code/module]
---

# documents.render

Turning templates into A4 PDFs, and PDF pages into pictures for the preview.

File: `src/documents/render.py`, 81 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class FontsOnly(URLFetcher)` | Documents may load the bundled fonts and nothing else: no network, no other files. |  | 21 |
| `make_pdf(template, context)` |  | [documents.services](documents.services.md) | 43 |
| `page_count(pdf)` |  | [documents.services](documents.services.md) | 48 |
| `page_picture(pdf, number, width=1000)` | One page as PNG, exactly as it will print. `number` starts at 1. | [documents.views](documents.views.md) | 53 |
| `qr_picture(address, border=4)` |  | [documents.services](documents.services.md) | 63 |
| `photo_picture(attachment, side=500)` |  | [documents.reports](documents.reports.md) | 70 |

Only used inside: `_font_css`.


## Connections

- **Uses:** nothing else in the project
- **Used by:** [documents.reports](documents.reports.md), [documents.services](documents.services.md), [documents.views](documents.views.md)
- **Tests that touch it:** [tests.test_documents](tests.test_documents.md)
