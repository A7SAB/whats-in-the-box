---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.adding

The page “Add item”. First somebody says what it is: something from the list, or something new. Then the page asks
only for what is always asked about that, where it is and how many. Everything else is folded away.

Nothing here is needed twice: the address or the form always says what was chosen, so it works without JavaScript.

File: `src/inventory/adding.py`, 594 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class What` |  |  | 36 |
| `what_is_it(request)` |  |  | 55 |
| `amounts(products)` | {product id: “1m: 3 · 2m: 5”}: how many there are of each kind. |  | 104 |
| `class Ask` | One question. With `options` it is a row of buttons, and `other` is where to type something else. |  | 150 |
| `class DetailRow(forms.Form)` | Something more to say, such as “Length”. A row without anything in it is ignored. |  | 162 |
| `class DetailRows(forms.BaseFormSet)` | `asked` are the names that the page asks for already. Without `may_name`, only known names can be used. |  | 180 |
| `detail_rows(data=None, **kwargs)` |  | [inventory.editing](inventory.editing.md) | 220 |
| `detail_names()` |  | [inventory.editing](inventory.editing.md) | 225 |
| `class AddForm(ItemForm)` |  |  | 229 |
| `item_new(request)` |  |  | 463 |

Only used inside: `_number`, `_has_identity`, `_choose`, `_quiet`, `_carry_over`, `_likely_place`, `_add`, `_with_answers`, `_settle`, `_start`, `_added`.


## Connections

- **Uses:** [core.limits](core.limits.md), [core.models](core.models.md), [core.web](core.web.md), [inventory.forms](inventory.forms.md), [inventory.models](inventory.models.md), [inventory.places](inventory.places.md), [inventory.services](inventory.services.md), [inventory.setups](inventory.setups.md)
- **Used by:** [inventory.editing](inventory.editing.md)
