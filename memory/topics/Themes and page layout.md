---
kind: topic
tags: [topic/output]
---

# Themes and page layout

- Seven themes in light and dark, seven fonts, four text sizes, two row spacings. All in [core.appearance](../code/core.appearance.md).
- `themes.css`, `fonts.css` and `icons.svg` are **generated** by [core.management.commands.build_assets](../code/core.management.commands.build_assets.md). Change the source, not the result; a test compares them.
- A theme is one colour with its own tints. See [One colour for a theme](../decisions/One%20colour%20for%20a%20theme.md).
- **The layout follows the reader's text.** The server works out at which width `narrow.css` and `phone.css` start, from the text size and the font. Larger text gets the phone layout on a bigger screen.
- On a phone, tables become lists.
- `app.js` only adds comfort. Everything works without it.
- Icons are from Lucide, in one file, listed in [inventory.icons](../code/inventory.icons.md).

Tests check the contrast of every palette: [tests.test_system](../code/tests.test_system.md). See [Nothing inline in the pages](../decisions/Nothing%20inline%20in%20the%20pages.md), [Templates](../code/Templates.md).
