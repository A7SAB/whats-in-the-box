---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.views

No description in the file. 79 functions and classes.

File: `src/inventory/views.py`, 1214 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `ticked(request)` | The items ticked in the catalogue. A model's own box stands for several: “12,13,14”. | [documents.views](documents.views.md) | 82 |
| `read_filters(request, given=None)` | The catalogue's filters, from the address or from a form that repeats them. | [documents.views](documents.views.md) | 92 |
| `catalogue(request)` |  |  | 139 |
| `filter_save(request)` | Saved filters are personal, so everyone may keep some. |  | 175 |
| `filter_delete(request, pk)` |  |  | 187 |
| `bulk_groups(request)` | Put the ticked items in groups, or take them out. |  | 196 |
| `model_detail(request, pk)` |  |  | 241 |
| `model_edit(request, pk)` |  |  | 284 |
| `model_serials(request, pk)` | Fill in serial numbers later, all on one page. |  | 309 |
| `version_form(request, pk, version=None)` | Add a version, or change one. |  | 330 |
| `version_delete(request, pk, version)` |  |  | 358 |
| `model_combine(request, pk)` | Similar models, such as “PLA green” and “PLA red”, become versions of one. |  | 368 |
| `model_archive(request, pk)` |  |  | 428 |
| `model_delete(request, pk)` |  |  | 437 |
| `model_image(request, pk)` |  |  | 462 |
| `item_detail(request, pk)` |  |  | 469 |
| `item_condition(request, pk)` | One tap says how something is now. Of a counted amount it can be a part. |  | 527 |
| `item_new(request)` |  |  | 543 |
| `item_edit(request, pk)` |  |  | 734 |
| `item_split(request, pk)` | Turn a counted amount into numbered pieces. |  | 782 |
| `item_adjust(request, pk)` |  |  | 794 |
| `may_take(actor)` |  |  | 818 |
| `stopped(item)` | Why nobody can take this now, or nothing. |  | 822 |
| `item_take(request, pk)` | Take one thing, or give it to somebody, from its own page. |  | 829 |
| `taken_text(loans)` | What just happened, and what is expected now. | [inventory.scan](inventory.scan.md) | 857 |
| `item_take_over(request, pk)` | “I have it now”, after scanning the label on something that a colleague had. |  | 869 |
| `loan_return(request, pk)` | One tap puts it back where it came from. The page behind “Somewhere else” asks where, and how many. |  | 885 |
| `loan_pass(request, pk)` | Give what you have to somebody else. |  | 908 |
| `loan_close(request, pk)` |  |  | 930 |
| `loans(request)` | Everybody sees what is in use and where it belongs. Names are for those who may see them. |  | 937 |
| `given(request)` |  |  | 948 |
| `my_items(request)` | What I took and should bring back, and what is my own. |  | 955 |
| `item_short(request, pk)` | The address on item labels from before version 1.6.1, and where the newer ones lead after signing in. |  | 968 |
| `item_move(request, pk)` |  |  | 975 |
| `item_archive(request, pk)` |  |  | 989 |
| `item_delete(request, pk)` |  |  | 998 |
| `attachment_add(request, pk)` |  |  | 1012 |
| `attachment_delete(request, pk)` |  |  | 1024 |
| `attachment_file(request, pk)` | Files are served through here, so they need a signed-in session like everything else. |  | 1031 |
| `export(request)` | Exports whatever the catalogue is currently showing. |  | 1049 |
| `import_template(request)` |  |  | 1064 |
| `import_page(request)` |  |  | 1080 |
| `categories(request)` |  |  | 1107 |
| `category_image(request, pk)` |  |  | 1114 |
| `logo(request, pk)` |  |  | 1119 |
| `category_form(request, pk=None)` |  |  | 1142 |
| `groups(request)` |  |  | 1167 |
| `group_form(request, pk=None)` |  |  | 1174 |
| `locations(request)` |  |  | 1180 |
| `location_form(request, pk=None)` |  |  | 1188 |
| `entry_action(request, kind, pk)` | Archive, restore or delete a category, group or location. |  | 1201 |

Only used inside: `_number`, `_room`, `_choices`, `_tidy_query`, `_change_groups`, `_history`, `_by_version`, `_shared_attributes`, `_brands`, `_words`, `_combine`, `_picture`, `_choosable`, `_alike`, `_editor`, `_added_text`, `_typed`, `_fill_in`, `_offered`, `_usual_place`, `_places`, `_starting_point`, `_add`, `_new_model`, `_save`, `_after_loan`, `_csv`, `_entry_form`.


## Connections

- **Uses:** [audit.models](audit.models.md), [core.models](core.models.md), [core.web](core.web.md), [inventory.alerts](inventory.alerts.md), [inventory.csv_io](inventory.csv_io.md), [inventory.forms](inventory.forms.md), [inventory.icons](inventory.icons.md), [inventory.models](inventory.models.md), [inventory.places](inventory.places.md), [inventory.search](inventory.search.md), [inventory.services](inventory.services.md), [inventory.setup_form](inventory.setup_form.md), [inventory.setups](inventory.setups.md)
- **Used by:** [documents.views](documents.views.md), [inventory.scan](inventory.scan.md), [inventory.template_views](inventory.template_views.md)
