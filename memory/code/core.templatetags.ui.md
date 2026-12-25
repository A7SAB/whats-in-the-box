---
generated: true
kind: module
app: core
tags: [code/module]
---

# core.templatetags.ui

No description in the file. 21 functions and classes.

File: `src/core/templatetags/ui.py`, 171 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `icon(name, extra='')` | A Lucide icon. Always decorative: the text next to it carries the meaning. |  | 10 |
| `query(context, **changes)` | The current address with some query parameters replaced. |  | 17 |
| `can(caps, code)` |  |  | 29 |
| `rules(category)` | A category's rules, for the script on the item form. |  | 34 |
| `commas(value)` |  |  | 40 |
| `filesize(value)` |  |  | 45 |
| `field(bound, help_text=None)` |  |  | 54 |
| `admin_pages(context)` |  |  | 60 |
| `initials(user)` |  |  | 68 |
| `show(value)` | A before or after value from the audit log, in readable form. |  | 74 |
| `concat(text, value)` |  |  | 85 |
| `dashless(name)` |  |  | 90 |
| `spaced(value)` |  |  | 95 |
| `chip(category, extra='')` | A category's picture, or its icon on its colour when it has none. |  | 100 |
| `logo(pk, extra='')` |  |  | 112 |
| `picture(product, extra='')` | The photo of a model, or else the picture of its category. |  | 118 |
| `model_places(product, limit=3)` | Where the listed pieces of an item, or of one line of it, are, added up by place, with the fullest place first. |  | 128 |
| `holder_of(context, loan)` | Who has it, or nothing for people who may not know. Every page that shows a name goes through here. |  | 143 |
| `state(item)` | One piece in a word or two. |  | 149 |
| `must_fill(category)` | What people have to fill in besides the name, or nothing. |  | 159 |
| `site_logo(context)` | The site's own logo, or the standard one. The name beside it is the text alternative. |  | 167 |


## Connections

- **Uses:** [core.views](core.views.md)
