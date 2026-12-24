---
generated: true
kind: module
app: core
tags: [code/module]
---

# core.appearance

Colour themes, typefaces and text sizes.

This file is the single source for the palettes. `manage.py build_assets`
turns it into static/css/themes.css, and the test suite checks that every
palette meets WCAG AA contrast in light and dark.

File: `src/core/appearance.py`, 96 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class Theme` |  |  | 11 |
| `resolve(user, site)` | Combine a person's choices with the branch defaults. | [core.context](core.context.md) | 87 |

Only used inside: `_p`.


## Connections

- **Uses:** nothing else in the project
- **Used by:** [accounts.models](accounts.models.md), [core.context](core.context.md), [core.management.commands.build_assets](core.management.commands.build_assets.md), [core.models](core.models.md), [core.views](core.views.md)
- **Tests that touch it:** [tests.test_system](tests.test_system.md)
