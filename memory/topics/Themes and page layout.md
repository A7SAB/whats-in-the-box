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
- **Long names wrap, and break only when one word is too long for its line.** `body` has `overflow-wrap: break-word`. Use `anywhere` only where something may become narrower than its longest word, and give it a line to itself first. Test a new page with names at [their limits](../../wiki/reference/limits.md).
- `app.js` only adds comfort. Everything works without it.
- **A button that needs a choice asks for it.** For ticks, put `data-ask-tick` (the name of the boxes) and `data-ask` (the question) on the form. A button that needs none has `data-ask-nothing`. For fields, use `required` without `novalidate` where the server can only answer at the top of another page. The server always checks too, for browsers without the script.
- **Rows that can be added** (`data-rows`) have a tick box to remove them. The script puts a button in its place, and hides the row with the box ticked, because the server counts the rows.
- Icons are from Lucide, in one file, listed in [inventory.icons](../code/inventory.icons.md).

Tests check the contrast of every palette: [tests.test_system](../code/tests.test_system.md). See [Nothing inline in the pages](../decisions/Nothing%20inline%20in%20the%20pages.md), [Templates](../code/Templates.md).
