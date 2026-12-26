---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.views

No description in the file. 65 functions and classes.

File: `src/inventory/views.py`, 1002 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `ticked(request)` | The items ticked in the catalogue. A model's own box stands for several: “12,13,14”. | [documents.views](documents.views.md) | 79 |
| `read_filters(request, given=None)` | The catalogue's filters, from the address or from a form that repeats them. | [documents.views](documents.views.md) | 89 |
| `catalogue(request)` |  |  | 136 |
| `filter_save(request)` | Saved filters are personal, so everyone may keep some. |  | 172 |
| `filter_delete(request, pk)` |  |  | 184 |
| `bulk_groups(request)` | Put the ticked items in groups, or take them out. |  | 193 |
| `model_detail(request, pk)` |  |  | 238 |
| `model_serials(request, pk)` | Fill in serial numbers later, all on one page. |  | 287 |
| `version_form(request, pk, version=None)` | Add a version, or change one. |  | 311 |
| `version_delete(request, pk, version)` |  |  | 341 |
| `model_combine(request, pk)` | Similar models, such as “PLA green” and “PLA red”, become versions of one. |  | 351 |
| `model_archive(request, pk)` |  |  | 411 |
| `model_delete(request, pk)` |  |  | 420 |
| `model_image(request, pk)` |  |  | 445 |
| `item_detail(request, pk)` |  |  | 452 |
| `item_condition(request, pk)` | One tap says how something is now. Of a counted amount it can be a part. |  | 512 |
| `item_edit(request, pk)` |  |  | 528 |
| `item_split(request, pk)` | Turn a counted amount into numbered pieces. |  | 576 |
| `item_adjust(request, pk)` |  |  | 588 |
| `may_take(actor)` |  |  | 612 |
| `stopped(item)` | Why nobody can take this now, or nothing. |  | 616 |
| `item_take(request, pk)` | Take one thing, or give it to somebody, from its own page. |  | 623 |
| `taken_text(loans)` | What just happened, and what is expected now. | [inventory.scan](inventory.scan.md) | 651 |
| `item_take_over(request, pk)` | “I have it now”, after scanning the label on something that a colleague had. |  | 663 |
| `loan_return(request, pk)` | One tap puts it back where it came from. The page behind “Somewhere else” asks where, and how many. |  | 679 |
| `loan_pass(request, pk)` | Give what you have to somebody else. |  | 702 |
| `loan_close(request, pk)` |  |  | 724 |
| `loans(request)` | Everybody sees what is in use and where it belongs. Names are for those who may see them. |  | 731 |
| `given(request)` |  |  | 742 |
| `my_items(request)` | What I took and should bring back, and what is my own. |  | 749 |
| `item_short(request, pk)` | The address on item labels from before version 1.6.1, and where the newer ones lead after signing in. |  | 762 |
| `item_move(request, pk)` |  |  | 769 |
| `item_archive(request, pk)` |  |  | 783 |
| `item_delete(request, pk)` |  |  | 792 |
| `attachment_add(request, pk)` |  |  | 806 |
| `attachment_delete(request, pk)` |  |  | 818 |
| `attachment_file(request, pk)` | Files are served through here, so they need a signed-in session like everything else. |  | 825 |
| `export(request)` | Exports whatever the catalogue is currently showing. |  | 843 |
| `import_template(request)` |  |  | 858 |
| `import_page(request)` |  |  | 874 |
| `categories(request)` | The categories, each with the templates for it, and the templates for all of them. |  | 901 |
| `category_image(request, pk)` |  |  | 918 |
| `logo(request, pk)` |  |  | 923 |
| `category_form(request, pk=None)` |  |  | 946 |
| `groups(request)` |  |  | 971 |
| `group_form(request, pk=None)` |  |  | 978 |
| `entry_action(request, kind, pk)` | Archive, restore or delete a category, group or location. |  | 987 |

Only used inside: `_number`, `_room`, `_choices`, `_tidy_query`, `_change_groups`, `_history`, `_by_version`, `_shared_attributes`, `_brands`, `_words`, `_combine`, `_picture`, `_choosable`, `_alike`, `_save`, `_after_loan`, `_csv`, `_entry_form`.


## Connections

- **Uses:** [audit.models](audit.models.md), [core.models](core.models.md), [core.web](core.web.md), [inventory.alerts](inventory.alerts.md), [inventory.arranging](inventory.arranging.md), [inventory.csv_io](inventory.csv_io.md), [inventory.forms](inventory.forms.md), [inventory.icons](inventory.icons.md), [inventory.models](inventory.models.md), [inventory.places](inventory.places.md), [inventory.search](inventory.search.md), [inventory.services](inventory.services.md), [inventory.setups](inventory.setups.md)
- **Used by:** [documents.views](documents.views.md), [inventory.location_views](inventory.location_views.md), [inventory.scan](inventory.scan.md), [inventory.template_views](inventory.template_views.md)
