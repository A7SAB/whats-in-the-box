---
kind: history
date: 2026-12-24
type: fix
version: 1.6.0
summary: Putting something in by scanning while it is still on loan no longer counts it twice.
tags: [history]
---

# Things on loan were counted twice

**What was wrong:** when something that was still on loan was put in by scanning, it was counted twice.

**What was done:** fixed together with the work on who has what in 1.6.0.

**See:** [Who has what](../topics/Who%20has%20what.md), [Stock](../topics/Stock.md), [inventory.scan](../code/inventory.scan.md)
