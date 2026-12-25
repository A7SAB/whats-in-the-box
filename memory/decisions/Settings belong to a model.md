---
kind: decision
tags: [decision]
---

# Settings belong to a model

**Decision:** how something is followed, its attributes, versions, condition labels and alerts belong to the model. The category only gives the usual way. Since the version after 1.6.1.

**Why:** filament of one brand comes in ten colors. As ten models it was typed ten times, and one color could run out without anybody seeing it. And some things in a category are counted while others aren't worth counting.

**How:** versions are a table between the model and its items, and `Item` stayed what is really there. So ids, stock, loans, history and printed labels stayed the same.

**Considered:** layers with levels that people make themselves. It was dropped: nobody can say where a thing is counted then. Three fixed levels (model, version, piece) hold everything that was asked for.

**Watch:** names such as “Used” or “Color” are examples. The code must work with whatever people write. See [Settings of a model](../topics/Settings%20of%20a%20model.md), [Only the name is required](Only%20the%20name%20is%20required.md).
