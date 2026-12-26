---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.setups

The settings of a model: how it is followed, its attributes, versions, condition labels and alerts. And templates.

A “setup” is a dict with all of these settings. A model has its own copy of it, spread over its tables;
a template has one as JSON. `clean_setup` is the only place that decides what a setup may look like, and
`setup_of` and `change_setup` read and write the one of a model. A template is copied into a model when that
is made, and never read again.

File: `src/inventory/setups.py`, 904 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `clean_choices(value)` | [{"name", "colour"}], without empty ones and doubles. A plain text is fine too. | [inventory.setup_form](inventory.setup_form.md) | 73 |
| `clean_setup(raw)` | A complete and tidy setup. Raises a ValidationError with a message for each part that is wrong. | [inventory.packs](inventory.packs.md), [inventory.setup_form](inventory.setup_form.md) | 132 |
| `setup_of(product)` | The settings that a model has now, in the same form. | [inventory.adding](inventory.adding.md), [inventory.csv_io](inventory.csv_io.md), [inventory.editing](inventory.editing.md), [inventory.forms](inventory.forms.md), [inventory.packs](inventory.packs.md), [inventory.template_views](inventory.template_views.md) | 178 |
| `asked_as(row)` | An attribute of a setup as something that `clean_value` can check with, before there is a model. | [inventory.adding](inventory.adding.md), [inventory.packs](inventory.packs.md) | 190 |
| `in_words(setup)` | For the audit log: every part as short text. |  | 195 |
| `find_attribute(label)` |  | [inventory.adding](inventory.adding.md), [inventory.csv_io](inventory.csv_io.md), [inventory.views](inventory.views.md) | 213 |
| `known_labels()` | Every name to suggest: what people typed before, here or in a category. | [inventory.adding](inventory.adding.md), [inventory.setup_form](inventory.setup_form.md), [inventory.views](inventory.views.md) | 217 |
| `make_room(actor, label, value)` | “12m” doesn't fit an attribute that takes numbers, so from now on it takes any text. Dates stay dates. | [inventory.adding](inventory.adding.md) | 253 |
| `clean_value(field, raw)` | One value of a CategoryField, Attribute or ProductAttribute, as it is stored. Empty stays empty. | [inventory.adding](inventory.adding.md), [inventory.csv_io](inventory.csv_io.md), [inventory.packs](inventory.packs.md), [inventory.services](inventory.services.md) | 272 |
| `create_product(actor, *, template=None, setup=None, place=None, values=None, image=None, **details)` | A new model with settings of its own. `template` fills in what `details` and `setup` leave out. | [inventory.adding](inventory.adding.md), [inventory.csv_io](inventory.csv_io.md), [inventory.packs](inventory.packs.md) | 298 |
| `change_setup(actor, product, setup, *, place=None, values=None, expected_version=None)` | Replace the settings of a model. `values` may leave attributes out; those keep what they have. | [inventory.adding](inventory.adding.md), [inventory.csv_io](inventory.csv_io.md), [inventory.editing](inventory.editing.md), [inventory.template_views](inventory.template_views.md) | 356 |
| `in_sentence(label)` | “Length” is “length” inside a sentence, but “CAS number” stays as it is. | [inventory.adding](inventory.adding.md), [inventory.views](inventory.views.md) | 494 |
| `version_for(actor, product, given, before=None)` | The version with these values. It is made when it doesn't exist. Without any value there is none. | [inventory.adding](inventory.adding.md), [inventory.csv_io](inventory.csv_io.md), [inventory.editing](inventory.editing.md), [inventory.forms](inventory.forms.md), [inventory.packs](inventory.packs.md), [inventory.views](inventory.views.md) | 562 |
| `start_from(template)` | The setup of something new, with or without a template. | [inventory.adding](inventory.adding.md) | 604 |
| `with_details(setup, rows)` | A copy of a setup that also asks for `rows`: [{"label", "always"}]. Each combination gets its own count. | [inventory.adding](inventory.adding.md) | 611 |
| `add_details(actor, product, rows)` | Let an item say more, with `rows` as in `with_details`. `old` is what the ones that are here already have. | [inventory.adding](inventory.adding.md), [inventory.editing](inventory.editing.md) | 634 |
| `with_condition(setup, name)` | (a copy of the setup that has this condition label, the id of the label). | [inventory.adding](inventory.adding.md) | 657 |
| `update_version(actor, variant, given=None, *, low_stock_at=None, alert_on=None)` | Change its values, and its own alert. Empty means that it follows the model. | [inventory.packs](inventory.packs.md), [inventory.views](inventory.views.md) | 668 |
| `delete_version(actor, variant)` | Only one that nothing belongs to. Otherwise archiving its items is the way. | [inventory.views](inventory.views.md) | 703 |
| `combine(actor, product, others, label, names, kind='choice')` | Turn similar models into versions of one. `names` is {model id: value}, for `product` as well. | [inventory.views](inventory.views.md) | 714 |
| `about(template)` | One line on what a template does. | [inventory.adding](inventory.adding.md), [inventory.views](inventory.views.md) | 767 |
| `save_template(actor, template=None, *, image=None, remove_image=False, expected_version=None, **values)` | Create or change a template. What was made with it stays as it is. | [inventory.packs](inventory.packs.md), [inventory.template_views](inventory.template_views.md) | 798 |
| `clone_template(actor, template, name='', *, image=None, remove_image=False, **changes)` | A copy, with `changes` to its category, details or setup. The original stays as it is. | [inventory.template_views](inventory.template_views.md) | 843 |
| `set_template_archived(actor, template, archived)` |  | [inventory.template_views](inventory.template_views.md) | 859 |
| `delete_template(actor, template)` | What was made with it stays, and keeps its settings and locks. | [inventory.template_views](inventory.template_views.md) | 870 |
| `same_template(category, setup)` | A template that would fill in the same settings, for this category or for all. |  | 880 |
| `template_from(actor, product)` | Save the settings of a model as a template, unless there is one like it. Everybody who adds things may do this. | [inventory.template_views](inventory.template_views.md) | 891 |

Only used inside: `_days`, `_text`, `_rows`, `_conditions`, `_attributes`, `_attribute`, `_change_kind`, `_add_choices`, `_use_known_kinds`, `_changed_parts`, `_without_choices`, `_values`, `_choice_names`, `_write_setup`, `_write_attributes`, `_is_used`, `_change_level`, `_follow_along`, `_version_values`, `_same_version`, `_version_name`, `_new_version`, `_fill_in`, `_find_by_version`, `_clean_template`, `_template_words`, `_save_template`.


## Connections

- **Uses:** [audit.log](audit.log.md), [inventory.models](inventory.models.md), [inventory.services](inventory.services.md)
- **Used by:** [inventory.adding](inventory.adding.md), [inventory.csv_io](inventory.csv_io.md), [inventory.editing](inventory.editing.md), [inventory.forms](inventory.forms.md), [inventory.packs](inventory.packs.md), [inventory.services](inventory.services.md), [inventory.setup_form](inventory.setup_form.md), [inventory.template_views](inventory.template_views.md), [inventory.views](inventory.views.md)
- **Tests that touch it:** [tests.test_adding_and_using](tests.test_adding_and_using.md), [tests.test_attention](tests.test_attention.md), [tests.test_data_in_and_out](tests.test_data_in_and_out.md), [tests.test_details](tests.test_details.md), [tests.test_setup_pages](tests.test_setup_pages.md), [tests.test_setups](tests.test_setups.md)
