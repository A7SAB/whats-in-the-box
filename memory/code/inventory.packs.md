---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.packs

Packs: logos for categories, and ready-made lists of categories, groups, templates, models and places.

A pack is a JSON file, or a zip with that file as pack.json and its pictures. wiki/reference/pack-format.md
describes the format. Reading one checks all of it, so what is stored is always usable.
Adding a pack stores it; nothing in the inventory changes until somebody picks what to
take over from it, and that only adds what isn't there yet. Packs hold data, never code.

The models in a pack are models without a record: suggestions, that the catalogue leaves out until there
is one. A template can't have versions, and one for each suggestion would fill the list of templates.

File: `src/inventory/packs.py`, 1007 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class PackError(ValidationError)` | What is wrong with a pack, one line for each problem, with the place in the file. | [inventory.pack_views](inventory.pack_views.md) | 64 |
| `class Checker` | Walks through the JSON, returns clean values and collects every problem it meets. |  | 70 |
| `check(data)` | The clean content of a pack. Raises PackError with everything that is wrong. |  | 152 |
| `read_json(text)` | Text to clean content. The place of a typing mistake is part of the message. | [inventory.pack_views](inventory.pack_views.md) | 478 |
| `read_file(upload)` | (content, {logo id: cleaned picture}) from an uploaded .json or .zip. | [inventory.pack_views](inventory.pack_views.md) | 495 |
| `built_in()` | {id: content} of the packs that come with the application. | [inventory.pack_views](inventory.pack_views.md) | 547 |
| `find(slug)` | (content, Pack or None for a built-in one), or None. | [inventory.pack_views](inventory.pack_views.md) | 553 |
| `complete(content)` | A pack that was stored before 1.7 lacks what is new since then. |  | 561 |
| `store(actor, content, pictures)` | Keep a pack, or replace the one with the same id. Categories follow its logos to the new version. | [inventory.pack_views](inventory.pack_views.md) | 572 |
| `store_pictures(actor, name, uploads)` | A logo pack from loose pictures. Using the name of an earlier one adds to that. | [inventory.pack_views](inventory.pack_views.md) | 623 |
| `check_empty(slug, name)` |  |  | 652 |
| `remove(actor, pack)` | What was taken over from it stays. Categories with one of its logos go back to their icon. | [inventory.pack_views](inventory.pack_views.md) | 658 |
| `plan(actor, content, pack=None)` | What the pack has, next to what is here. Each row has a key to pick it by. | [inventory.pack_views](inventory.pack_views.md) | 668 |
| `count_new(planned)` |  | [inventory.pack_views](inventory.pack_views.md) | 774 |
| `take_over(actor, content, pack, chosen)` | Add the chosen rows that aren't here yet. Returns how many of each were added. | [inventory.pack_views](inventory.pack_views.md) | 779 |
| `make(actor, name, *, groups=False, templates=False, models=False, locations=False)` | (file name, bytes) of a pack with this inventory's own lists. No amounts, people or serial numbers. | [inventory.pack_views](inventory.pack_views.md) | 867 |
| `download(content, pack)` | The file that gives this same pack back when it is added somewhere else. | [inventory.pack_views](inventory.pack_views.md) | 941 |

Only used inside: `_length`, `_logos`, `_categories`, `_groups`, `_Library`, `_settings`, `_low`, `_shared`, `_templates`, `_models`, `_values`, `_versions`, `_version_name`, `_locations`, `_only_once`, `_read_zip`, `_read_member`, `_store_logo`, `_bytes`, `_delete_logo`, `_slug`, `_clash`, `_new_versions`, `_settings_note`, `_identity`, `_category_note`, `_setup`, `_add_versions`, `_save`, `_share_settings`, `_share_model`, `_as_file`, `_lean`, `_lean_choices`, `_splitting`, `_lean_version`, `_lean_settings`, `_write`.


## Connections

- **Uses:** [audit.log](audit.log.md), [inventory.icons](inventory.icons.md), [inventory.models](inventory.models.md), [inventory.services](inventory.services.md), [inventory.setups](inventory.setups.md), [inventory.uploads](inventory.uploads.md)
- **Used by:** [inventory.pack_views](inventory.pack_views.md)
- **Tests that touch it:** [tests.test_data_in_and_out](tests.test_data_in_and_out.md), [tests.test_details](tests.test_details.md), [tests.test_packs](tests.test_packs.md)
