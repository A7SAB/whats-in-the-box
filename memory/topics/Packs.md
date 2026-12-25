---
kind: topic
tags: [topic/inventory]
---

# Packs

A pack is a file with ready-made lists and logos: categories, groups, locations, templates and models with versions. JSON, or a zip with pictures. The format is in [the guide on packs](../../wiki/reference/pack-format.md), and eight come with the application: [Ready-made packs](../code/Ready-made%20packs.md).

[inventory.packs](../code/inventory.packs.md) works in three steps, and knows nothing about pages:

1. `check` reads everything and names every problem, with its place in the file.
2. `plan` puts it next to what is already here. Probably-the-same models are marked and not ticked.
3. `take_over` adds the chosen rows through the normal services.

- **Adding a pack changes nothing** until somebody picks rows, and then it only adds. See [Packs are data](../decisions/Packs%20are%20data.md).
- A newer pack with the same `id` replaces the old one and offers only what is new.
- A category or a location that is refused stops everything; nothing is half added.
- Pictures are made again as PNG. SVG is refused, because it can contain scripts.
- A refused pack comes with a text to paste into an assistant. The skill in `skills/inventory-packs` helps Claude to make and correct packs; a test compares the skill and the guide with the code.
- Format 2 has settings, attributes, versions and templates. Version 1 still loads. Models that come from a pack stay models, hidden until something is added.
- **Type a list** (`store_products`) makes a pack from lines of text, mostly for one manufacturer. The settings of a template can go along. It goes through `check` as every pack does.
- `brands` and `brand_of` find the manufacturers. `?brand=` filters the pages, and `make` takes a brand to share only that.
- Every ready-made pack has a template or two, for what isn't in its list. They have no brands, so “By manufacturer” shows up only with somebody's own packs.
- On the screen, a model in a pack is an “item”.
- Quantities, serial numbers and people are never in a shared pack.

Tables: [Table Pack](../code/Table%20Pack.md), [Table Logo](../code/Table%20Logo.md). Pages: [inventory.pack_views](../code/inventory.pack_views.md). Tests: [tests.test_packs](../code/tests.test_packs.md).
