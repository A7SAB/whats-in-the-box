---
kind: decision
tags: [decision]
---

# The old name stays inside

**Decision:** the project is called What's in the Box, but the folder, containers, image and volumes are still `branch-inventory`.

**Why:** Docker finds the data by those names. Renaming them would start with an empty database, and the old one would seem lost.

**Watch:** don't tidy this up. If it must change, it needs a step that moves the volumes. See [Containers](../system/Containers.md).
