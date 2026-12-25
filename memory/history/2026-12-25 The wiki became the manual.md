---
kind: history
date: 2026-12-25
type: change
version: next
summary: The wiki was written again as the primary documentation, with tutorials, concepts, diagrams, error messages and a complete reference.
tags: [history]
---

# The wiki became the manual

**Why:** the first wiki read as if one engineer had written it for another. It was short, assumed that people knew the ideas, and sent them to other files for the rest. The owner asked for a manual that somebody can follow without opening the code.

**What was done:** all pages are new, sorted after Diátaxis. The technical guides from `docs` are now part of it, and the old files point there. The messages come from the running application, from about 150 situations that were tried one by one. Everything runs through one made-up example. The screenshots have numbers, and the website can draw Mermaid without asking another server.

**Watch out:** the pages quote messages and buttons word for word. When one changes in the code, search `wiki` for it. The format of packs moved to `wiki/reference/pack-format.md`, and a test compares it with the code. The commands that need Docker, such as `setup.sh` and `update.sh`, were checked by reading them, not by running them.

**See:** [How to keep the wiki](../how-to/How%20to%20keep%20the%20wiki.md), [Known issues](../project/Known%20issues.md), [A wiki for people who use it](2026-12-25%20A%20wiki%20for%20people%20who%20use%20it.md), [A website for the wiki](2026-12-25%20A%20website%20for%20the%20wiki.md)
