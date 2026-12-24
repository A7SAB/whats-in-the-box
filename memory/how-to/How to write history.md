---
kind: how-to
tags: [how-to]
---

# How to write history

One note for each change or solved issue, in `memory/history`. The file name is the date and a short title, such as `2026-12-24 Previews could stop the web server.md`. The [list](../history/History.md) is made by `python memory/refresh.py`.

```
---
kind: history
date: 2026-12-24
type: fix
version: 1.6.1
summary: One sentence that says what is different now.
tags: [history]
---

# Previews could stop the web server

**What was wrong:** what people saw.

**Why:** the cause. For a change, why it was wanted.

**What was done:** the solution, and what was tried and dropped.

**Watch out:** what could bring it back. Leave this out if there is nothing.

**See:** links to the notes on the subject and the code.
```

- `type` is `fix` for a solved issue and `change` for everything else.
- `version` is the release it is part of, or `next`.
- The links under **See** put the note in the right place in the graph. Use at least one.
- Don't rewrite old history. If something turned out differently, write a new note and link the old one.
- No names of people, and nothing from a real installation.
