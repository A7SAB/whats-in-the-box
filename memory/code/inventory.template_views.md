---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.template_views

Pages for the settings of one model, and for templates.

File: `src/inventory/template_views.py`, 163 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `model_setup(request, pk)` |  |  | 22 |
| `class TemplateForm(forms.Form)` |  |  | 58 |
| `listing(request)` |  |  | 106 |
| `template_form(request, pk=None)` |  |  | 116 |
| `template_image(request, pk)` |  |  | 144 |
| `template_action(request, pk)` |  |  | 150 |

Only used inside: `_keep_as_template`, `_about`.


## Connections

- **Uses:** [core.web](core.web.md), [inventory.forms](inventory.forms.md), [inventory.models](inventory.models.md), [inventory.setup_form](inventory.setup_form.md), [inventory.setups](inventory.setups.md), [inventory.views](inventory.views.md)
