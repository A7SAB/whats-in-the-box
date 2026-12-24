---
kind: history
date: 2026-12-24
type: fix
version: 1.6.1
summary: Opening a preview with several pages no longer stops the web server for a moment.
tags: [history]
---

# Previews could stop the web server

**What was wrong:** opening a preview with several pages could crash a web worker.

**Why:** the browser asks for the pages at the same time, so several threads used PDFium at once. PDFium can't do that.

**What was done:** a lock lets one thread at a time use PDFium.

**Watch out:** new code that uses PDFium needs the same lock.

**See:** [documents.render](../code/documents.render.md), [Reports and labels as PDF](../topics/Reports%20and%20labels%20as%20PDF.md)
