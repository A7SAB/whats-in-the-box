---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.uploads

Checking uploaded files by their content, never by their name.

File: `src/inventory/uploads.py`, 87 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `clean_upload(upload)` | Return (content, content type). Images are re-encoded, which drops any hidden payload and metadata such as GPS position. | [inventory.services](inventory.services.md) | 14 |
| `clean_picture(upload, side=320)` | A square picture for a category, cropped from the middle. | [inventory.services](inventory.services.md) | 28 |
| `clean_category_logo(data, side=320)` | A logo from a pack: whole, on a transparent square. | [inventory.packs](inventory.packs.md) | 43 |
| `clean_logo(upload)` | A logo keeps its shape and transparency, and always becomes a PNG. | [core.views](core.views.md) | 76 |

Only used inside: `_reencode`.


## Connections

- **Uses:** nothing else in the project
- **Used by:** [core.views](core.views.md), [inventory.packs](inventory.packs.md), [inventory.services](inventory.services.md)
