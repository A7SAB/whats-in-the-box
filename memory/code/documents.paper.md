---
generated: true
kind: module
app: documents
tags: [code/module]
---

# documents.paper

Everything about fitting labels on A4. All sizes are in millimetres.

File: `src/documents/paper.py`, 191 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class Sheet` |  | [documents.services](documents.services.md) | 29 |
| `class Design` | How one label is divided between the code and the text. |  | 52 |
| `design(width, height)` |  | [documents.services](documents.services.md) | 66 |
| `fit(number, name, details, area, largest=72.0)` | The largest type that fits. Returns (name size in points, number size, detail size, name, details). | [documents.services](documents.services.md) | 92 |
| `text_width(text, size, slug)` | Width in mm of one line. Letters that the font lacks count as wide ones. |  | 129 |
| `class Strip` | One line of text beside the code, with a smaller line under it when there are details. |  | 136 |
| `strip(height, number, name, details, *, code=True, shortest=0, two_lines=False)` | Fits a label into a height by letting it grow sideways, and by smaller type only at the paper's edge. | [documents.services](documents.services.md) | 155 |
| `flow(widths, height)` | [(page, left, top)] for labels of different lengths, row after row. | [documents.services](documents.services.md) | 181 |

Only used inside: `_lines`, `_letter_widths`.


## Connections

- **Uses:** nothing else in the project
- **Used by:** [documents.forms](documents.forms.md), [documents.services](documents.services.md), [documents.views](documents.views.md)
- **Tests that touch it:** [tests.test_documents](tests.test_documents.md)
