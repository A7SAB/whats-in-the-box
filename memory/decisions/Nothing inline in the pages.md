---
kind: decision
tags: [decision]
---

# Nothing inline in the pages

**Decision:** no `style="…"`, no `<script>` with code in it, no `onclick`. The content security policy forbids them, and a test looks for them.

**Why:** if somebody gets text into a page that should not be there, the browser doesn't run it.

**Watch:** put styles in `app.css` and behaviour in `app.js`, with `data-…` attributes. Pages must work without JavaScript. PDF templates are different: they aren't pages.

See [Themes and page layout](../topics/Themes%20and%20page%20layout.md), [Path of a request](../system/Path%20of%20a%20request.md).
