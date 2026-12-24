---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.pack_views

Pages for packs: ready-made lists and logos that people can add, take over and share.

File: `src/inventory/pack_views.py`, 192 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class AddPackForm(forms.Form)` |  |  | 18 |
| `class ManyFiles(forms.FileField)` |  |  | 31 |
| `class LogosForm(forms.Form)` |  |  | 39 |
| `class ShareForm(forms.Form)` |  |  | 44 |
| `listing(request)` |  |  | 84 |
| `add(request)` |  |  | 90 |
| `add_logos(request)` |  |  | 114 |
| `detail(request, slug)` |  |  | 128 |
| `download(request, slug)` |  |  | 162 |
| `share(request)` |  |  | 171 |
| `remove(request, slug)` |  |  | 188 |

Only used inside: `_summary`, `_card`, `_page`, `_question`, `_readable`, `_file`.


## Connections

- **Uses:** [core.web](core.web.md), [inventory.forms](inventory.forms.md), [inventory.models](inventory.models.md), [inventory.packs](inventory.packs.md)
