---
kind: history
date: 2026-12-25
type: change
version: next
summary: Categories and templates share one page, templates for every category can be found when adding, and packs can be typed, seen and shared by manufacturer.
tags: [history]
---

# Templates can be found and packs know manufacturers

**What was wrong:** the page Templates seemed to do nothing. All six ready-made templates, and new ones unless a category was chosen, are for every category. “Add item” showed those only to somebody who typed three letters of their name. Nothing on the page said where a template is used, and categories were on another page. Of the ready-made packs only one had a template, no page could show one manufacturer, and a list of products needed a JSON file.

**What was done:**
- One page, “Categories and templates”. Each category has its templates under it, with “Add template” beside it. Those for every category are below. `/manage/templates/` leads there.
- “Use” beside each template goes to “Add item”. If it needs a category, that is asked first and the template is remembered.
- “Start from a template” on “Add item” shows the ones for every category, with what they ask. A name that was typed is kept. The name of such a template is no longer filled in as the name of the item, because it could end up in an item that has that name.
- “Type a list” under Packs: manufacturer, category, one item on each line, and a template for all of them. It becomes an ordinary pack.
- “By manufacturer” on the pages of the packs, and when sharing. Items in a pack are in groups by category.
- Seven ready-made packs got templates, and are now version 3.

**Tried and dropped:** the products of real manufacturers as ready-made packs. They would be out of date soon, and the ready-made packs name no brands.

**See:** [Templates for new models](../topics/Templates%20for%20new%20models.md), [Packs](../topics/Packs.md), [Details instead of templates](../decisions/Details%20instead%20of%20templates.md), [inventory.packs](../code/inventory.packs.md)
