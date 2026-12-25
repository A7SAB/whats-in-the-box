---
kind: history
date: 2026-12-25
type: change
version: next
summary: The pages of the wiki also become a website on GitHub Pages, with a menu and a search.
tags: [history]
---

# A website for the wiki

**Why:** Markdown on GitHub has no menu or search, and isn't made for people who only want an answer on their phone. Asked for by the owner.

**What was done:** `website/build.py` makes the site from `wiki`, which stays the only copy of the text. Material for MkDocs was the usual choice, but its makers now only fix it and work on Zensical, so that was chosen. The diagram became a picture, because Mermaid loads a script from another server.

**Watch out:** the website is public and needs internet. An installation without internet has the wiki only as files. The application itself doesn't use any of this.

**See:** [How to keep the wiki](../how-to/How%20to%20keep%20the%20wiki.md), [A wiki for people who use it](2026-12-25%20A%20wiki%20for%20people%20who%20use%20it.md)
