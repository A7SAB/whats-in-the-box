---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.pack_views

Pages for packs: ready-made lists and logos that people can add, take over and share.

File: `src/inventory/pack_views.py`, 298 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class AddPackForm(forms.Form)` |  |  | 19 |
| `class ManyFiles(forms.FileField)` |  |  | 32 |
| `class LogosForm(forms.Form)` |  |  | 40 |
| `class ShareForm(forms.Form)` |  |  | 45 |
| `class ListForm(forms.Form)` | A pack from a typed list, for who has no pack file and doesn't want to write one. |  | 59 |
| `listing(request)` |  |  | 154 |
| `add(request)` |  |  | 160 |
| `new_list(request)` |  |  | 183 |
| `add_logos(request)` |  |  | 203 |
| `detail(request, slug)` |  |  | 217 |
| `download(request, slug)` |  |  | 268 |
| `share(request)` |  |  | 277 |
| `remove(request, slug)` |  |  | 294 |

Only used inside: `_brands_here`, `_summary`, `_card`, `_page`, `_chosen`, `_question`, `_readable`, `_by_category`, `_file`.


## Connections

- **Uses:** [core.web](core.web.md), [inventory.forms](inventory.forms.md), [inventory.models](inventory.models.md), [inventory.packs](inventory.packs.md)
