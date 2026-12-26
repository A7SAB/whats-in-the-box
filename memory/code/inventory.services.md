---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.services

Everything that changes the inventory.

The browser, the CLI and the CSV import all go through these functions, so
permissions, validation and the audit log work the same everywhere.

File: `src/inventory/services.py`, 1606 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `create_product(actor, *, image=None, **values)` |  | [inventory.csv_io](inventory.csv_io.md), [inventory.packs](inventory.packs.md) | 195 |
| `find_product(category, name, **values)` | The model with exactly these details, ignoring capitals. `values` may leave some out. |  | 222 |
| `update_product(actor, product, *, expected_version=None, image=None, remove_image=False, **values)` | Change what all pieces of a model share. | [core.management.commands.ctl](core.management.commands.ctl.md), [inventory.csv_io](inventory.csv_io.md), [inventory.editing](inventory.editing.md), [inventory.views](inventory.views.md) | 229 |
| `delete_product(actor, product)` | A model with everything in it. | [inventory.views](inventory.views.md) | 313 |
| `set_product_archived(actor, product, archived)` | Archive or restore every piece of a model. | [inventory.views](inventory.views.md) | 331 |
| `create_item(actor, *, stock=(), piece=None, number=None, **values)` | Add exactly one record: a piece, or a counted amount. | [inventory.csv_io](inventory.csv_io.md) | 359 |
| `product_for(actor, values)` | Take the shared details out of `values`, and find or create their model. | [core.management.commands.ctl](core.management.commands.ctl.md) | 370 |
| `add_items(actor, product, *, stock=(), serials=(), with_owner=False, **values)` | Add several of one model at once. Returns the records that were added or topped up. | [core.management.commands.ctl](core.management.commands.ctl.md), [inventory.adding](inventory.adding.md) | 436 |
| `set_condition(actor, item, key, quantity=None, location=None)` | Say how something is now, such as “Used”. Returns the record that has this label. | [core.management.commands.ctl](core.management.commands.ctl.md), [inventory.csv_io](inventory.csv_io.md), [inventory.views](inventory.views.md) | 531 |
| `set_variant(actor, item, variant)` | Say which version a record is, for example for what was there before the model had versions. | [inventory.csv_io](inventory.csv_io.md), [inventory.editing](inventory.editing.md), [inventory.views](inventory.views.md) | 606 |
| `update_item(actor, item, *, stock=None, expected_version=None, extra=None, groups=None, product=None, **values)` | Change details, and optionally replace the whole set of locations and quantities. | [core.management.commands.ctl](core.management.commands.ctl.md), [inventory.csv_io](inventory.csv_io.md), [inventory.editing](inventory.editing.md), [inventory.views](inventory.views.md) | 622 |
| `change_groups(actor, items, *, add=(), remove=())` | Put many items in groups, or take them out, in one go. Returns how many changed. | [inventory.views](inventory.views.md) | 713 |
| `set_serial_numbers(actor, product, serials)` | Fill in serial numbers later. `serials` is {item id: serial number}; empty ones are skipped. | [inventory.views](inventory.views.md) | 731 |
| `split_item(actor, item)` | Turn a counted amount into pieces, each where it is now. Returns the pieces. | [inventory.views](inventory.views.md) | 747 |
| `adjust_stock(actor, item, location, delta, note='')` | Add (positive) or take (negative) some of an item at one location. | [core.management.commands.ctl](core.management.commands.ctl.md), [inventory.views](inventory.views.md) | 818 |
| `move_stock(actor, item, source, target, quantity, note='')` |  | [inventory.views](inventory.views.md) | 846 |
| `set_item_archived(actor, item, archived)` |  | [core.management.commands.ctl](core.management.commands.ctl.md), [inventory.views](inventory.views.md) | 878 |
| `delete_item(actor, item)` | Delete one record. | [core.management.commands.ctl](core.management.commands.ctl.md), [inventory.views](inventory.views.md) | 899 |
| `delete_files_after_commit(files)` |  | [inventory.packs](inventory.packs.md), [inventory.setups](inventory.setups.md) | 924 |
| `set_owner(actor, item, owner=None, owner_name='')` | Make this somebody's own, or with nothing given the company's. | [inventory.views](inventory.views.md) | 949 |
| `take(actor, item, location, quantity, *, holder=None, person='', reason='', due=None, for_good=False)` | Take something for yourself, or hand it to somebody. It stays known who has it. | [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md) | 1016 |
| `take_many(actor, location, picks, **details)` | Several things from one place, for one person and one reason. `picks` is [(item, quantity)]. | [inventory.scan](inventory.scan.md) | 1061 |
| `give_back(actor, loan, location=None, quantity=None)` | Put it back where it came from, or in another place. Anybody who finds it may do this. | [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md) | 1094 |
| `back_to_owner(actor, loan)` | Whoever borrowed something gave it back to the person whose it is. | [inventory.views](inventory.views.md) | 1125 |
| `pass_on(actor, loan, *, holder=None, person='', reason='', due=None, for_good=False, quantity=None)` | From one person to another, without going back to the shelf first. | [inventory.views](inventory.views.md) | 1136 |
| `take_over(actor, item)` | “I have it now”: a colleague handed over a piece, and whoever has it scans its label. | [inventory.views](inventory.views.md) | 1163 |
| `close_entry(actor, loan)` | Stop following something that was given out, or that is lost or broken. The audit log keeps it all. | [inventory.views](inventory.views.md) | 1175 |
| `place_for(actor, room, cabinet='', spot='')` | Find or make the place where somebody puts a thing back. | [inventory.forms](inventory.forms.md) | 1191 |
| `add_attachment(actor, item, upload)` |  | [inventory.views](inventory.views.md) | 1202 |
| `delete_attachment(actor, attachment)` |  | [inventory.views](inventory.views.md) | 1228 |
| `put_in(actor, location, item, quantity)` |  | [inventory.scan](inventory.scan.md), [inventory.views](inventory.views.md) | 1248 |
| `label_at(actor, location, item, key)` | Seen in this place: how something is now that nobody counts. “None” is only about this place. | [inventory.scan](inventory.scan.md) | 1272 |
| `take_out(actor, location, item, quantity)` | Something that is used up, such as cables. Nobody is asked anything, and it is only counted down. | [inventory.scan](inventory.scan.md) | 1315 |
| `put_in_new(actor, location, name, quantity, photo=None)` | Put in something the catalogue doesn't know yet. It waits in the “Unsorted” group. | [inventory.scan](inventory.scan.md) | 1328 |
| `unsorted()` | The group and the category where scanned-in things wait for someone to sort them. |  | 1340 |
| `check_contents(actor, location, counts)` | Record a count. `counts` is {item id: (expected, counted)}; differences correct the stock. | [inventory.scan](inventory.scan.md) | 1364 |
| `add_numbered(actor, kind, room, count, cabinet='')` | Add several boxes, drawers or shelves at once, named by their number. | [core.management.commands.ctl](core.management.commands.ctl.md) | 1392 |
| `save_entry(actor, model, instance=None, *, image=None, remove_image=False, details=None, **values)` | Create or change a category, group or location. Categories can have a picture and extra details. | [core.management.commands.ctl](core.management.commands.ctl.md), [inventory.adding](inventory.adding.md), [inventory.arranging](inventory.arranging.md), [inventory.csv_io](inventory.csv_io.md), [inventory.forms](inventory.forms.md), [inventory.packs](inventory.packs.md), [inventory.views](inventory.views.md) | 1450 |
| `places_inside(place)` | What is in a room, cabinet or shelf, archived places too. They only have its name in common. | [inventory.arranging](inventory.arranging.md), [inventory.location_views](inventory.location_views.md) | 1526 |
| `set_entry_archived(actor, obj, archived)` |  | [inventory.arranging](inventory.arranging.md), [inventory.views](inventory.views.md) | 1553 |
| `delete_entry(actor, obj)` |  | [inventory.arranging](inventory.arranging.md), [inventory.views](inventory.views.md) | 1570 |
| `save_filter(user, name, query)` | Remember a combination of filters for this person. The same name replaces the old one. | [inventory.views](inventory.views.md) | 1596 |

Only used inside: `_clean`, `_quantity`, `_lock`, `_lock_product`, `_touch`, `_stock_of`, `_stock_changes`, `_clean_extra`, `_missing`, `_serial_number_lock`, `_check_details`, `_extra_text`, `_held`, `_check_single`, `_settle_label`, `_extra_labels`, `_check_can_be_single`, `_clean_product`, `_check_category`, `_create_product`, `_product_picture`, `_update_product`, `_change_category`, `_carry_details`, `_delete_product`, `_give_number`, `_create_item`, `_check_variant`, `_top_up`, `_show_up`, `_choose_condition`, `_move_to`, `_usable_groups`, `_group_names`, `_describe`, `_write_stock`, `_adjust`, `_move_stock`, `_set_archived`, `_delete_item`, `_check_owner`, `_check_model_owner`, `_may_go`, `_nothing_lent`, `_recipient`, `_open_loan`, `_loan_note`, `_lock_loan`, `_end`, `_go_home`, `_pass_on`, `_attach`, `_open_place`, `_bring`, `_settle_tracking`, `_save_details`, `_details_picture`, `_save_entry`, `_rename_inside`, `_nothing_inside`, `_in_use`.


## Connections

- **Uses:** [audit.log](audit.log.md), [core.models](core.models.md), [inventory.models](inventory.models.md), [inventory.setups](inventory.setups.md), [inventory.uploads](inventory.uploads.md)
- **Used by:** [core.management.commands.ctl](core.management.commands.ctl.md), [inventory.adding](inventory.adding.md), [inventory.arranging](inventory.arranging.md), [inventory.csv_io](inventory.csv_io.md), [inventory.editing](inventory.editing.md), [inventory.forms](inventory.forms.md), [inventory.location_views](inventory.location_views.md), [inventory.packs](inventory.packs.md), [inventory.scan](inventory.scan.md), [inventory.setups](inventory.setups.md), [inventory.views](inventory.views.md)
- **Tests that touch it:** [tests.helpers](tests.helpers.md), [tests.test_access](tests.test_access.md), [tests.test_adding_and_using](tests.test_adding_and_using.md), [tests.test_archives](tests.test_archives.md), [tests.test_attention](tests.test_attention.md), [tests.test_data_in_and_out](tests.test_data_in_and_out.md), [tests.test_details](tests.test_details.md), [tests.test_documents](tests.test_documents.md), [tests.test_inventory](tests.test_inventory.md), [tests.test_labels_in_public](tests.test_labels_in_public.md), [tests.test_locations_together](tests.test_locations_together.md), [tests.test_models_and_loans](tests.test_models_and_loans.md), [tests.test_packs](tests.test_packs.md), [tests.test_places_and_address](tests.test_places_and_address.md), [tests.test_setups](tests.test_setups.md), [tests.test_system](tests.test_system.md), [tests.test_upgrade](tests.test_upgrade.md), [tests.test_who_has_what](tests.test_who_has_what.md)
