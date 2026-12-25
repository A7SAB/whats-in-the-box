---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.forms

No description in the file. 32 functions and classes.

File: `src/inventory/forms.py`, 743 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class ChoiceOrNew(forms.ModelChoiceField)` | A list that ends with “+ New …”. Choosing that gives NEW instead of a record. |  | 22 |
| `class PersonChoice(forms.ModelChoiceField)` | People with an account, by the name that others know. |  | 33 |
| `class GroupChoices(forms.ModelMultipleChoiceField)` |  |  | 44 |
| `class Suggest(forms.TextInput)` | A text field that suggests what is in a list, and takes anything else as well. |  | 48 |
| `value_field(label, kind, choices=(), must=False, used=())` | A field for one detail or attribute. The service checks the value; `must` is only for the label. | [inventory.editing](inventory.editing.md) | 61 |
| `value_name(label)` | The name of the field for an attribute. The same for a template and for the model that is made from it. | [inventory.adding](inventory.adding.md) | 81 |
| `in_order(values)` | “2m” before “10m”. | [inventory.adding](inventory.adding.md) | 86 |
| `used_values(product)` | {Attribute.key: [values]} of what there is now of an item, for each detail that can differ. | [inventory.editing](inventory.editing.md) | 91 |
| `class SharedForm(forms.ModelForm)` | What all pieces of a model share. Collects the input; the service validates and saves. |  | 101 |
| `class ProductForm(SharedForm)` |  | [inventory.editing](inventory.editing.md) | 181 |
| `class ItemForm(SharedForm)` | The details of one piece or counted amount, together with those of its model. | [inventory.adding](inventory.adding.md) | 189 |
| `class EditForm(ItemForm)` | Shared details are only here while this is the only record of its model. With more, they are changed on the model's own page, where it is clear that it is about all of them. | [inventory.views](inventory.views.md) | 321 |
| `class LocationChoice(forms.ModelChoiceField)` |  |  | 391 |
| `class LocationOrNew(ChoiceOrNew, LocationChoice)` |  |  | 397 |
| `class StockRowForm(forms.Form)` |  |  | 401 |
| `class StockFormSet(forms.BaseFormSet)` |  |  | 417 |
| `stock_formset(data=None, item=None, place=None, may_create=False, only_places=False, must=False, serials=0)` | `place` is suggested for something new. | [inventory.adding](inventory.adding.md), [inventory.views](inventory.views.md) | 493 |
| `class AdjustForm(forms.Form)` |  | [inventory.views](inventory.views.md) | 504 |
| `class MoveForm(AdjustForm)` |  | [inventory.views](inventory.views.md) | 516 |
| `class CategoryForm(forms.ModelForm)` |  | [inventory.views](inventory.views.md) | 520 |
| `class GroupForm(forms.ModelForm)` |  | [inventory.views](inventory.views.md) | 549 |
| `class BulkGroupsForm(forms.Form)` | Putting many things in groups at once, or taking them out. | [inventory.views](inventory.views.md) | 555 |
| `class SaveFilterForm(forms.Form)` |  | [inventory.views](inventory.views.md) | 570 |
| `class LocationForm(forms.ModelForm)` |  | [inventory.views](inventory.views.md) | 574 |
| `class DetailForm(forms.Form)` |  |  | 582 |
| `details_formset(data=None, category=None)` |  | [inventory.views](inventory.views.md) | 589 |
| `class TakeForm(forms.Form)` | Who gets it and what for. One tap each in the usual case, because typed answers become “asdf”. | [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md) | 602 |
| `class ReturnForm(forms.Form)` | Putting something back in another place, or only a part of it. | [inventory.views](inventory.views.md) | 650 |
| `class NumberedForm(forms.Form)` |  | [inventory.scan](inventory.scan.md) | 683 |
| `class ImportForm(forms.Form)` |  | [inventory.views](inventory.views.md) | 692 |
| `class VersionForm(forms.Form)` | One kind of an item, called a version in the code: what makes it different, and its own alert. | [inventory.views](inventory.views.md) | 704 |

Only used inside: `_numeric`.


## Connections

- **Uses:** [accounts.models](accounts.models.md), [inventory.csv_io](inventory.csv_io.md), [inventory.icons](inventory.icons.md), [inventory.models](inventory.models.md), [inventory.places](inventory.places.md), [inventory.services](inventory.services.md), [inventory.setups](inventory.setups.md)
- **Used by:** [inventory.adding](inventory.adding.md), [inventory.editing](inventory.editing.md), [inventory.pack_views](inventory.pack_views.md), [inventory.scan](inventory.scan.md), [inventory.template_views](inventory.template_views.md), [inventory.views](inventory.views.md)
- **Tests that touch it:** [tests.test_adding_and_using](tests.test_adding_and_using.md), [tests.test_details](tests.test_details.md)
