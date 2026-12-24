---
kind: decision
tags: [decision]
---

# Models above items

**Decision:** details that identical things share are in a model (`Product`), above the items. Since 1.4.0.

**Why:** in 1.3 somebody who added five identical firewalls typed the same details five times. The list was long, and a change had to be made five times.

**How:** `Item` stayed the table for what is there, and the model was put above it. So items kept their ids, and with them stock, loans, files, history, old addresses and printed labels.

**Considered:** turning every amount into pieces during the upgrade. It wasn't done, because “5 pcs” would have become five invented pieces. People split them themselves, with “Split into pieces”.

**Watch:** never add up or drop anything when records are combined. See [Category, model, piece](../topics/Category%2C%20model%2C%20piece.md), [Upgrade from 1.3 to 1.4](../project/Upgrade%20from%201.3%20to%201.4.md).
