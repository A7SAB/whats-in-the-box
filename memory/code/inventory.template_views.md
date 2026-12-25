---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.template_views

Pages for the settings of one model, and for templates.

File: `src/inventory/template_views.py`, 152 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `model_setup(request, pk)` |  |  | 20 |
| `class TemplateForm(forms.Form)` |  |  | 56 |
| `listing(request)` | Templates are on the page of the categories. This is their address from before. |  | 92 |
| `template_form(request, pk=None)` |  |  | 102 |
| `template_image(request, pk)` |  |  | 133 |
| `template_action(request, pk)` |  |  | 139 |

Only used inside: `_keep_as_template`, `_to`.


## Connections

- **Uses:** [core.web](core.web.md), [inventory.forms](inventory.forms.md), [inventory.models](inventory.models.md), [inventory.setup_form](inventory.setup_form.md), [inventory.setups](inventory.setups.md), [inventory.views](inventory.views.md)
