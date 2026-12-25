---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.pack_views

Pages for packs: ready-made lists and logos that people can add, take over and share.

File: `src/inventory/pack_views.py`, 199 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class AddPackForm(forms.Form)` |  |  | 19 |
| `class ManyFiles(forms.FileField)` |  |  | 32 |
| `class LogosForm(forms.Form)` |  |  | 40 |
| `class ShareForm(forms.Form)` |  |  | 45 |
| `listing(request)` |  |  | 87 |
| `add(request)` |  |  | 93 |
| `add_logos(request)` |  |  | 117 |
| `detail(request, slug)` |  |  | 131 |
| `download(request, slug)` |  |  | 169 |
| `share(request)` |  |  | 178 |
| `remove(request, slug)` |  |  | 195 |

Only used inside: `_summary`, `_card`, `_page`, `_question`, `_readable`, `_file`.


## Connections

- **Uses:** [core.web](core.web.md), [inventory.forms](inventory.forms.md), [inventory.models](inventory.models.md), [inventory.packs](inventory.packs.md)
