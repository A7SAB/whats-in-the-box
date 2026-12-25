---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.setup_form

The editor for the settings of a model or a template: `SetupForm`, shown with inventory/setup_fields.html.

    form = SetupForm(request.POST or None, setup=setups.setup_of(product), actor=request.actor, locks=product.locks)
    if form.is_valid(): form.setup

Rows can be added, moved and removed without JavaScript. Those buttons send the form too: `is_valid` is false then,
without any errors, so a view shows the page again and nothing is lost. `quiet` keeps other forms on that page calm.

File: `src/inventory/setup_form.py`, 369 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `choices_as_text(choices, kind)` | One on each line. The color is only written when the name doesn't say it already. |  | 34 |
| `choices_from_text(text, kind)` |  |  | 40 |
| `class Row(forms.Form)` | One line of a list. An empty new one is ignored. |  | 55 |
| `class ConditionRow(Row)` |  |  | 78 |
| `class AttributeRow(Row)` |  |  | 88 |
| `class SetupForm(forms.Form)` | `locks` are the parts that a template has locked. Who manages templates may change those all the same. | [inventory.template_views](inventory.template_views.md), [inventory.views](inventory.views.md) | 156 |

Only used inside: `_must`, `_number`.


## Connections

- **Uses:** [inventory.models](inventory.models.md), [inventory.setups](inventory.setups.md)
- **Used by:** [inventory.template_views](inventory.template_views.md), [inventory.views](inventory.views.md)
- **Tests that touch it:** [tests.test_setup_pages](tests.test_setup_pages.md)
