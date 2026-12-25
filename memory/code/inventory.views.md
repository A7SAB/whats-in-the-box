---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.views

No description in the file. 67 functions and classes.

File: `src/inventory/views.py`, 1005 lines.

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
| `version_form(request, pk, version=None)` | Add a version, or change one. |  | 308 |
| `version_delete(request, pk, version)` |  |  | 338 |
| `model_combine(request, pk)` | Similar models, such as “PLA green” and “PLA red”, become versions of one. |  | 348 |
| `model_archive(request, pk)` |  |  | 408 |
| `model_delete(request, pk)` |  |  | 417 |
| `model_image(request, pk)` |  |  | 442 |
| `item_detail(request, pk)` |  |  | 449 |
| `item_condition(request, pk)` | One tap says how something is now. Of a counted amount it can be a part. |  | 509 |
| `item_edit(request, pk)` |  |  | 525 |
| `item_split(request, pk)` | Turn a counted amount into numbered pieces. |  | 573 |
| `item_adjust(request, pk)` |  |  | 585 |
| `may_take(actor)` |  |  | 609 |
| `stopped(item)` | Why nobody can take this now, or nothing. |  | 613 |
| `item_take(request, pk)` | Take one thing, or give it to somebody, from its own page. |  | 620 |
| `taken_text(loans)` | What just happened, and what is expected now. | [inventory.scan](inventory.scan.md) | 648 |
| `item_take_over(request, pk)` | “I have it now”, after scanning the label on something that a colleague had. |  | 660 |
| `loan_return(request, pk)` | One tap puts it back where it came from. The page behind “Somewhere else” asks where, and how many. |  | 676 |
| `loan_pass(request, pk)` | Give what you have to somebody else. |  | 699 |
| `loan_close(request, pk)` |  |  | 721 |
| `loans(request)` | Everybody sees what is in use and where it belongs. Names are for those who may see them. |  | 728 |
| `given(request)` |  |  | 739 |
| `my_items(request)` | What I took and should bring back, and what is my own. |  | 746 |
| `item_short(request, pk)` | The address on item labels from before version 1.6.1, and where the newer ones lead after signing in. |  | 759 |
| `item_move(request, pk)` |  |  | 766 |
| `item_archive(request, pk)` |  |  | 780 |
| `item_delete(request, pk)` |  |  | 789 |
| `attachment_add(request, pk)` |  |  | 803 |
| `attachment_delete(request, pk)` |  |  | 815 |
| `attachment_file(request, pk)` | Files are served through here, so they need a signed-in session like everything else. |  | 822 |
| `export(request)` | Exports whatever the catalogue is currently showing. |  | 840 |
| `import_template(request)` |  |  | 855 |
| `import_page(request)` |  |  | 871 |
| `categories(request)` |  |  | 898 |
| `category_image(request, pk)` |  |  | 905 |
| `logo(request, pk)` |  |  | 910 |
| `category_form(request, pk=None)` |  |  | 933 |
| `groups(request)` |  |  | 958 |
| `group_form(request, pk=None)` |  |  | 965 |
| `locations(request)` |  |  | 971 |
| `location_form(request, pk=None)` |  |  | 979 |
| `entry_action(request, kind, pk)` | Archive, restore or delete a category, group or location. |  | 992 |

Only used inside: `_number`, `_room`, `_choices`, `_tidy_query`, `_change_groups`, `_history`, `_by_version`, `_shared_attributes`, `_brands`, `_words`, `_combine`, `_picture`, `_choosable`, `_alike`, `_save`, `_after_loan`, `_csv`, `_entry_form`.


## Connections

- **Uses:** [audit.models](audit.models.md), [core.models](core.models.md), [core.web](core.web.md), [inventory.alerts](inventory.alerts.md), [inventory.csv_io](inventory.csv_io.md), [inventory.forms](inventory.forms.md), [inventory.icons](inventory.icons.md), [inventory.models](inventory.models.md), [inventory.places](inventory.places.md), [inventory.search](inventory.search.md), [inventory.services](inventory.services.md), [inventory.setups](inventory.setups.md)
- **Used by:** [documents.views](documents.views.md), [inventory.scan](inventory.scan.md), [inventory.template_views](inventory.template_views.md)
