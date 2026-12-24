---
generated: true
kind: module
app: core
tags: [code/module]
---

# core.management.commands.build_assets

Developer command: rebuild themes.css, fonts.css and icons.svg from their sources.

Usage: manage.py build_assets [--icons path/to/lucide-static/icons]
The results are committed, so an installation never needs to run this.

File: `src/core/management/commands/build_assets.py`, 83 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `tokens(values)` |  |  | 29 |
| `themes_css()` |  |  | 33 |
| `fonts_css(folder)` |  |  | 48 |
| `sprite(folder)` |  |  | 60 |
| `class Command(BaseCommand)` |  |  | 70 |


## Connections

- **Uses:** [core.appearance](core.appearance.md), [inventory.icons](inventory.icons.md)
- **Tests that touch it:** [tests.test_system](tests.test_system.md)
