---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.forms

No description in the file. 27 functions and classes.

File: `src/inventory/forms.py`, 580 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class ChoiceOrNew(forms.ModelChoiceField)` | A list that ends with “+ New …”. Choosing that gives NEW instead of a record. |  | 18 |
| `class PersonChoice(forms.ModelChoiceField)` | People with an account, by the name that others know. |  | 29 |
| `class GroupChoices(forms.ModelMultipleChoiceField)` |  |  | 40 |
| `class SharedForm(forms.ModelForm)` | What all pieces of a model share. Collects the input; the service validates and saves. |  | 44 |
| `class ProductForm(SharedForm)` |  | [inventory.views](inventory.views.md) | 108 |
| `class ItemForm(SharedForm)` | The details of one piece or counted amount, together with those of its model. |  | 116 |
| `class AddForm(ItemForm)` |  | [inventory.views](inventory.views.md) | 187 |
| `class EditForm(ItemForm)` | Shared details are only here while this is the only record of its model. With more, they are changed on the model's own page, where it is clear that it is about all of them. | [inventory.views](inventory.views.md) | 234 |
| `class LocationChoice(forms.ModelChoiceField)` |  |  | 293 |
| `class LocationOrNew(ChoiceOrNew, LocationChoice)` |  |  | 299 |
| `class StockRowForm(forms.Form)` |  |  | 303 |
| `class StockFormSet(forms.BaseFormSet)` |  |  | 318 |
| `stock_formset(data=None, item=None, place=None, may_create=False)` | `place` is suggested for something new. | [inventory.views](inventory.views.md) | 373 |
| `class AdjustForm(forms.Form)` |  | [inventory.views](inventory.views.md) | 384 |
| `class MoveForm(AdjustForm)` |  | [inventory.views](inventory.views.md) | 396 |
| `class CategoryForm(forms.ModelForm)` |  | [inventory.views](inventory.views.md) | 400 |
| `class GroupForm(forms.ModelForm)` |  | [inventory.views](inventory.views.md) | 429 |
| `class BulkGroupsForm(forms.Form)` | Putting many things in groups at once, or taking them out. | [inventory.views](inventory.views.md) | 435 |
| `class SaveFilterForm(forms.Form)` |  | [inventory.views](inventory.views.md) | 450 |
| `class LocationForm(forms.ModelForm)` |  | [inventory.views](inventory.views.md) | 454 |
| `class DetailForm(forms.Form)` |  |  | 462 |
| `details_formset(data=None, category=None)` |  | [inventory.views](inventory.views.md) | 469 |
| `class TakeForm(forms.Form)` | Who gets it and what for. One tap each in the usual case, because typed answers become “asdf”. | [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md) | 482 |
| `class ReturnForm(forms.Form)` | Putting something back in another place, or only a part of it. | [inventory.views](inventory.views.md) | 530 |
| `class NumberedForm(forms.Form)` |  | [inventory.scan](inventory.scan.md) | 563 |
| `class ImportForm(forms.Form)` |  | [inventory.views](inventory.views.md) | 572 |

Only used inside: `_numeric`.


## Connections

- **Uses:** [accounts.models](accounts.models.md), [inventory.csv_io](inventory.csv_io.md), [inventory.icons](inventory.icons.md), [inventory.models](inventory.models.md), [inventory.services](inventory.services.md)
- **Used by:** [inventory.pack_views](inventory.pack_views.md), [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md)
