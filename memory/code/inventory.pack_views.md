---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.pack_views

Pages for packs: ready-made lists and logos that people can add, take over and share.

File: `src/inventory/pack_views.py`, 300 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class AddPackForm(forms.Form)` |  |  | 19 |
| `class ManyFiles(forms.FileField)` |  |  | 33 |
| `class LogosForm(forms.Form)` |  |  | 41 |
| `class ShareForm(forms.Form)` |  |  | 47 |
| `class ListForm(forms.Form)` | A pack from a typed list, for who has no pack file and doesn't want to write one. |  | 61 |
| `listing(request)` |  |  | 156 |
| `add(request)` |  |  | 162 |
| `new_list(request)` |  |  | 185 |
| `add_logos(request)` |  |  | 205 |
| `detail(request, slug)` |  |  | 219 |
| `download(request, slug)` |  |  | 270 |
| `share(request)` |  |  | 279 |
| `remove(request, slug)` |  |  | 296 |

Only used inside: `_brands_here`, `_summary`, `_card`, `_page`, `_chosen`, `_question`, `_readable`, `_by_category`, `_file`.


## Connections

- **Uses:** [core.web](core.web.md), [inventory.forms](inventory.forms.md), [inventory.models](inventory.models.md), [inventory.packs](inventory.packs.md)
