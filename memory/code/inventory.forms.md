---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.forms

No description in the file. 31 functions and classes.

File: `src/inventory/forms.py`, 799 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class ChoiceOrNew(forms.ModelChoiceField)` | A list that ends with “+ New …”. Choosing that gives NEW instead of a record. |  | 21 |
| `class PersonChoice(forms.ModelChoiceField)` | People with an account, by the name that others know. |  | 32 |
| `class GroupChoices(forms.ModelMultipleChoiceField)` |  |  | 43 |
| `class Suggest(forms.TextInput)` | A text field that suggests what is in a list, and takes anything else as well. |  | 47 |
| `value_field(label, kind, choices=(), must=False)` | A field for one detail or attribute. The service checks the value; `must` is only for the label. |  | 60 |
| `value_name(label)` | The name of the field for an attribute. The same for a template and for the model that is made from it. |  | 75 |
| `class SharedForm(forms.ModelForm)` | What all pieces of a model share. Collects the input; the service validates and saves. |  | 80 |
| `class ProductForm(SharedForm)` |  | [inventory.views](inventory.views.md) | 159 |
| `class ItemForm(SharedForm)` | The details of one piece or counted amount, together with those of its model. |  | 167 |
| `class AddForm(ItemForm)` |  | [inventory.views](inventory.views.md) | 296 |
| `class EditForm(ItemForm)` | Shared details are only here while this is the only record of its model. With more, they are changed on the model's own page, where it is clear that it is about all of them. | [inventory.views](inventory.views.md) | 400 |
| `class LocationChoice(forms.ModelChoiceField)` |  |  | 465 |
| `class LocationOrNew(ChoiceOrNew, LocationChoice)` |  |  | 471 |
| `class StockRowForm(forms.Form)` |  |  | 475 |
| `class StockFormSet(forms.BaseFormSet)` |  |  | 490 |
| `stock_formset(data=None, item=None, place=None, may_create=False, rows=None, only_places=False)` | `place` is suggested for something new. `rows` is what was filled in before the form changed. | [inventory.views](inventory.views.md) | 549 |
| `class AdjustForm(forms.Form)` |  | [inventory.views](inventory.views.md) | 560 |
| `class MoveForm(AdjustForm)` |  | [inventory.views](inventory.views.md) | 572 |
| `class CategoryForm(forms.ModelForm)` |  | [inventory.views](inventory.views.md) | 576 |
| `class GroupForm(forms.ModelForm)` |  | [inventory.views](inventory.views.md) | 605 |
| `class BulkGroupsForm(forms.Form)` | Putting many things in groups at once, or taking them out. | [inventory.views](inventory.views.md) | 611 |
| `class SaveFilterForm(forms.Form)` |  | [inventory.views](inventory.views.md) | 626 |
| `class LocationForm(forms.ModelForm)` |  | [inventory.views](inventory.views.md) | 630 |
| `class DetailForm(forms.Form)` |  |  | 638 |
| `details_formset(data=None, category=None)` |  | [inventory.views](inventory.views.md) | 645 |
| `class TakeForm(forms.Form)` | Who gets it and what for. One tap each in the usual case, because typed answers become “asdf”. | [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md) | 658 |
| `class ReturnForm(forms.Form)` | Putting something back in another place, or only a part of it. | [inventory.views](inventory.views.md) | 706 |
| `class NumberedForm(forms.Form)` |  | [inventory.scan](inventory.scan.md) | 739 |
| `class ImportForm(forms.Form)` |  | [inventory.views](inventory.views.md) | 748 |
| `class VersionForm(forms.Form)` | One version of a model: what makes it different, and its own alert. | [inventory.views](inventory.views.md) | 760 |

Only used inside: `_numeric`.


## Connections

- **Uses:** [accounts.models](accounts.models.md), [inventory.csv_io](inventory.csv_io.md), [inventory.icons](inventory.icons.md), [inventory.models](inventory.models.md), [inventory.services](inventory.services.md), [inventory.setups](inventory.setups.md)
- **Used by:** [inventory.pack_views](inventory.pack_views.md), [inventory.scan](inventory.scan.md), [inventory.template_views](inventory.template_views.md), [inventory.views](inventory.views.md)
- **Tests that touch it:** [tests.test_adding_and_using](tests.test_adding_and_using.md)
