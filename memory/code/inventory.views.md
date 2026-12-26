---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.views

No description in the file. 69 functions and classes.

File: `src/inventory/views.py`, 1030 lines.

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
| `model_serials(request, pk)` | Fill in serial numbers later, all on one page. |  | 289 |
| `version_form(request, pk, version=None)` | Add a version, or change one. |  | 313 |
| `version_delete(request, pk, version)` |  |  | 343 |
| `model_combine(request, pk)` | Similar models, such as “PLA green” and “PLA red”, become versions of one. |  | 353 |
| `model_archive(request, pk)` |  |  | 413 |
| `model_delete(request, pk)` |  |  | 422 |
| `model_image(request, pk)` |  |  | 447 |
| `item_detail(request, pk)` |  |  | 454 |
| `item_condition(request, pk)` | One tap says how something is now. Of a counted amount it can be a part. |  | 514 |
| `item_edit(request, pk)` |  |  | 530 |
| `item_split(request, pk)` | Turn a counted amount into numbered pieces. |  | 578 |
| `item_adjust(request, pk)` |  |  | 590 |
| `may_take(actor)` |  |  | 614 |
| `stopped(item)` | Why nobody can take this now, or nothing. |  | 618 |
| `item_take(request, pk)` | Take one thing, or give it to somebody, from its own page. |  | 625 |
| `taken_text(loans)` | What just happened, and what is expected now. | [inventory.scan](inventory.scan.md) | 653 |
| `item_take_over(request, pk)` | “I have it now”, after scanning the label on something that a colleague had. |  | 665 |
| `loan_return(request, pk)` | One tap puts it back where it came from. The page behind “Somewhere else” asks where, and how many. |  | 681 |
| `loan_pass(request, pk)` | Give what you have to somebody else. |  | 704 |
| `loan_close(request, pk)` |  |  | 726 |
| `loans(request)` | Everybody sees what is in use and where it belongs. Names are for those who may see them. |  | 733 |
| `given(request)` |  |  | 745 |
| `my_items(request)` | What I took and should bring back, and what is my own. |  | 752 |
| `may_see_all_personal(actor)` |  |  | 762 |
| `personal_things(request)` | What belongs to people, person by person. Also what they gave away: it is still theirs. |  | 778 |
| `item_short(request, pk)` | The address on item labels from before version 1.6.1, and where the newer ones lead after signing in. |  | 790 |
| `item_move(request, pk)` |  |  | 797 |
| `item_archive(request, pk)` |  |  | 811 |
| `item_delete(request, pk)` |  |  | 820 |
| `attachment_add(request, pk)` |  |  | 834 |
| `attachment_delete(request, pk)` |  |  | 846 |
| `attachment_file(request, pk)` | Files are served through here, so they need a signed-in session like everything else. |  | 853 |
| `export(request)` | Exports whatever the catalogue is currently showing. |  | 871 |
| `import_template(request)` |  |  | 886 |
| `import_page(request)` |  |  | 902 |
| `categories(request)` | The categories, each with the templates for it, and the templates for all of them. |  | 929 |
| `category_image(request, pk)` |  |  | 946 |
| `logo(request, pk)` |  |  | 951 |
| `category_form(request, pk=None)` |  |  | 974 |
| `groups(request)` |  |  | 999 |
| `group_form(request, pk=None)` |  |  | 1006 |
| `entry_action(request, kind, pk)` | Archive, restore or delete a category, group or location. |  | 1015 |

Only used inside: `_number`, `_room`, `_choices`, `_tidy_query`, `_change_groups`, `_history`, `_by_version`, `_shared_attributes`, `_brands`, `_words`, `_combine`, `_picture`, `_choosable`, `_alike`, `_save`, `_after_loan`, `_personal`, `_with_places`, `_csv`, `_entry_form`.


## Connections

- **Uses:** [audit.models](audit.models.md), [core.models](core.models.md), [core.web](core.web.md), [inventory.alerts](inventory.alerts.md), [inventory.arranging](inventory.arranging.md), [inventory.csv_io](inventory.csv_io.md), [inventory.forms](inventory.forms.md), [inventory.icons](inventory.icons.md), [inventory.models](inventory.models.md), [inventory.places](inventory.places.md), [inventory.search](inventory.search.md), [inventory.services](inventory.services.md), [inventory.setups](inventory.setups.md)
- **Used by:** [documents.views](documents.views.md), [inventory.location_views](inventory.location_views.md), [inventory.scan](inventory.scan.md), [inventory.template_views](inventory.template_views.md)
