---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.views

No description in the file. 67 functions and classes.

File: `src/inventory/views.py`, 1016 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `ticked(request)` | The items ticked in the catalogue. A model's own box stands for several: “12,13,14”. | [documents.views](documents.views.md) | 80 |
| `read_filters(request, given=None)` | The catalogue's filters, from the address or from a form that repeats them. | [documents.views](documents.views.md) | 90 |
| `catalogue(request)` |  |  | 137 |
| `filter_save(request)` | Saved filters are personal, so everyone may keep some. |  | 173 |
| `filter_delete(request, pk)` |  |  | 185 |
| `bulk_groups(request)` | Put the ticked items in groups, or take them out. |  | 194 |
| `model_detail(request, pk)` |  |  | 239 |
| `model_serials(request, pk)` | Fill in serial numbers later, all on one page. |  | 288 |
| `version_form(request, pk, version=None)` | Add a version, or change one. |  | 309 |
| `version_delete(request, pk, version)` |  |  | 339 |
| `model_combine(request, pk)` | Similar models, such as “PLA green” and “PLA red”, become versions of one. |  | 349 |
| `model_archive(request, pk)` |  |  | 409 |
| `model_delete(request, pk)` |  |  | 418 |
| `model_image(request, pk)` |  |  | 443 |
| `item_detail(request, pk)` |  |  | 450 |
| `item_condition(request, pk)` | One tap says how something is now. Of a counted amount it can be a part. |  | 510 |
| `item_edit(request, pk)` |  |  | 526 |
| `item_split(request, pk)` | Turn a counted amount into numbered pieces. |  | 574 |
| `item_adjust(request, pk)` |  |  | 586 |
| `may_take(actor)` |  |  | 610 |
| `stopped(item)` | Why nobody can take this now, or nothing. |  | 614 |
| `item_take(request, pk)` | Take one thing, or give it to somebody, from its own page. |  | 621 |
| `taken_text(loans)` | What just happened, and what is expected now. | [inventory.scan](inventory.scan.md) | 649 |
| `item_take_over(request, pk)` | “I have it now”, after scanning the label on something that a colleague had. |  | 661 |
| `loan_return(request, pk)` | One tap puts it back where it came from. The page behind “Somewhere else” asks where, and how many. |  | 677 |
| `loan_pass(request, pk)` | Give what you have to somebody else. |  | 700 |
| `loan_close(request, pk)` |  |  | 722 |
| `loans(request)` | Everybody sees what is in use and where it belongs. Names are for those who may see them. |  | 729 |
| `given(request)` |  |  | 740 |
| `my_items(request)` | What I took and should bring back, and what is my own. |  | 747 |
| `item_short(request, pk)` | The address on item labels from before version 1.6.1, and where the newer ones lead after signing in. |  | 760 |
| `item_move(request, pk)` |  |  | 767 |
| `item_archive(request, pk)` |  |  | 781 |
| `item_delete(request, pk)` |  |  | 790 |
| `attachment_add(request, pk)` |  |  | 804 |
| `attachment_delete(request, pk)` |  |  | 816 |
| `attachment_file(request, pk)` | Files are served through here, so they need a signed-in session like everything else. |  | 823 |
| `export(request)` | Exports whatever the catalogue is currently showing. |  | 841 |
| `import_template(request)` |  |  | 856 |
| `import_page(request)` |  |  | 872 |
| `categories(request)` | The categories, each with the templates for it, and the templates for all of them. |  | 899 |
| `category_image(request, pk)` |  |  | 916 |
| `logo(request, pk)` |  |  | 921 |
| `category_form(request, pk=None)` |  |  | 944 |
| `groups(request)` |  |  | 969 |
| `group_form(request, pk=None)` |  |  | 976 |
| `locations(request)` |  |  | 982 |
| `location_form(request, pk=None)` |  |  | 990 |
| `entry_action(request, kind, pk)` | Archive, restore or delete a category, group or location. |  | 1003 |

Only used inside: `_number`, `_room`, `_choices`, `_tidy_query`, `_change_groups`, `_history`, `_by_version`, `_shared_attributes`, `_brands`, `_words`, `_combine`, `_picture`, `_choosable`, `_alike`, `_save`, `_after_loan`, `_csv`, `_entry_form`.


## Connections

- **Uses:** [audit.models](audit.models.md), [core.models](core.models.md), [core.web](core.web.md), [inventory.alerts](inventory.alerts.md), [inventory.csv_io](inventory.csv_io.md), [inventory.forms](inventory.forms.md), [inventory.icons](inventory.icons.md), [inventory.models](inventory.models.md), [inventory.places](inventory.places.md), [inventory.search](inventory.search.md), [inventory.services](inventory.services.md), [inventory.setups](inventory.setups.md)
- **Used by:** [documents.views](documents.views.md), [inventory.scan](inventory.scan.md), [inventory.template_views](inventory.template_views.md)
