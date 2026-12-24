---
kind: decision
tags: [decision]
---

# Packs are data

**Decision:** a pack is only read, against a strict list of keys. Adding it changes nothing until somebody picks rows, and then rows are only added.

**Why:** packs come from strangers on the internet. And a list that changes what you typed yourself can't be trusted.

**Watch:** never let a pack hold code, or overwrite things by itself. When the format changes so that old versions can't read it, raise `format_version`. See [Packs](../topics/Packs.md).
