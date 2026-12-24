---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.views

No description in the file. 62 functions and classes.

File: `src/inventory/views.py`, 881 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `ticked(request)` | The items ticked in the catalogue. A model's own box stands for several: “12,13,14”. | [documents.views](documents.views.md) | 54 |
| `read_filters(request, given=None)` | The catalogue's filters, from the address or from a form that repeats them. | [documents.views](documents.views.md) | 64 |
| `catalogue(request)` |  |  | 103 |
| `filter_save(request)` | Saved filters are personal, so everyone may keep some. |  | 130 |
| `filter_delete(request, pk)` |  |  | 142 |
| `bulk_groups(request)` | Put the ticked items in groups, or take them out. |  | 151 |
| `model_detail(request, pk)` |  |  | 196 |
| `model_edit(request, pk)` |  |  | 220 |
| `model_serials(request, pk)` | Fill in serial numbers later, all on one page. |  | 245 |
| `model_archive(request, pk)` |  |  | 267 |
| `model_delete(request, pk)` |  |  | 276 |
| `model_image(request, pk)` |  |  | 301 |
| `item_detail(request, pk)` |  |  | 308 |
| `item_new(request)` |  |  | 336 |
| `item_edit(request, pk)` |  |  | 424 |
| `item_split(request, pk)` | Turn a counted amount into numbered pieces. |  | 467 |
| `item_adjust(request, pk)` |  |  | 479 |
| `may_take(actor)` |  |  | 497 |
| `item_take(request, pk)` | Take one thing, or give it to somebody, from its own page. |  | 502 |
| `taken_text(loans)` | What just happened, and what is expected now. | [inventory.scan](inventory.scan.md) | 527 |
| `item_take_over(request, pk)` | “I have it now”, after scanning the label on something that a colleague had. |  | 539 |
| `loan_return(request, pk)` | One tap puts it back where it came from. The page behind “Somewhere else” asks where, and how many. |  | 555 |
| `loan_pass(request, pk)` | Give what you have to somebody else. |  | 578 |
| `loan_close(request, pk)` |  |  | 600 |
| `loans(request)` | Everybody sees what is in use and where it belongs. Names are for those who may see them. |  | 607 |
| `given(request)` |  |  | 618 |
| `my_items(request)` | What I took and should bring back, and what is my own. |  | 625 |
| `item_short(request, pk)` | The address on item labels from before version 1.6.1, and where the newer ones lead after signing in. |  | 638 |
| `item_move(request, pk)` |  |  | 645 |
| `item_archive(request, pk)` |  |  | 659 |
| `item_delete(request, pk)` |  |  | 668 |
| `attachment_add(request, pk)` |  |  | 682 |
| `attachment_delete(request, pk)` |  |  | 694 |
| `attachment_file(request, pk)` | Files are served through here, so they need a signed-in session like everything else. |  | 701 |
| `export(request)` | Exports whatever the catalogue is currently showing. |  | 719 |
| `import_template(request)` |  |  | 731 |
| `import_page(request)` |  |  | 747 |
| `categories(request)` |  |  | 774 |
| `category_image(request, pk)` |  |  | 781 |
| `logo(request, pk)` |  |  | 786 |
| `category_form(request, pk=None)` |  |  | 809 |
| `groups(request)` |  |  | 834 |
| `group_form(request, pk=None)` |  |  | 841 |
| `locations(request)` |  |  | 847 |
| `location_form(request, pk=None)` |  |  | 855 |
| `entry_action(request, kind, pk)` | Archive, restore or delete a category, group or location. |  | 868 |

Only used inside: `_number`, `_room`, `_choices`, `_tidy_query`, `_change_groups`, `_history`, `_brands`, `_picture`, `_places`, `_starting_point`, `_add`, `_new_model`, `_save`, `_after_loan`, `_csv`, `_entry_form`.


## Connections

- **Uses:** [audit.models](audit.models.md), [core.models](core.models.md), [core.web](core.web.md), [inventory.csv_io](inventory.csv_io.md), [inventory.forms](inventory.forms.md), [inventory.icons](inventory.icons.md), [inventory.models](inventory.models.md), [inventory.places](inventory.places.md), [inventory.search](inventory.search.md), [inventory.services](inventory.services.md)
- **Used by:** [documents.views](documents.views.md), [inventory.scan](inventory.scan.md)
