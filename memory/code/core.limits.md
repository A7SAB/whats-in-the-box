---
generated: true
kind: module
app: core
tags: [code/module]
---

# core.limits

How long a text may be, counted in one way everywhere.

The limits themselves are the `max_length` of the fields. This says how to count and what to tell people. Two rules:

- A line break is one character. A browser counts it as one but sends two, so a text that fitted in the page was
  refused by the server.
- A text that is too long is refused with the two numbers. It is never cut off, because nobody would notice.

`app.js` counts in the same way while people type.

File: `src/core/limits.py`, 53 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `length(text)` |  |  | 18 |
| `use_everywhere()` | Django makes these validators itself, for each form field and model field with a `max_length`. |  | 22 |
| `of(model, field)` |  | [inventory.adding](inventory.adding.md), [inventory.arranging](inventory.arranging.md), [inventory.services](inventory.services.md) | 28 |
| `check(text, most)` |  | [inventory.adding](inventory.adding.md), [inventory.arranging](inventory.arranging.md) | 32 |
| `class LimitedTexts` | For a model with long texts. Django only checks their `max_length` in forms, not for an import or a command. | [inventory.models](inventory.models.md) | 37 |


## Connections

- **Uses:** nothing else in the project
- **Used by:** [inventory.adding](inventory.adding.md), [inventory.arranging](inventory.arranging.md), [inventory.models](inventory.models.md), [inventory.services](inventory.services.md)
- **Tests that touch it:** [tests.test_limits](tests.test_limits.md)
