---
kind: decision
tags: [decision]
---

# Label numbers never change

**Decision:** the number on a label is the id of the record. It never changes and is never used again.

**Why:** labels are printed and stuck on shelves. An old label must not open another box.

**Watch**
- A restore must keep ids and set the numbering after the highest one. [core.archives](../code/core.archives.md) does both.
- Moving or renaming a box keeps its number.
- `/b/…` and `/i/…` must keep working, also without the random part.
- The old address must keep working too: [Address and host names](../system/Address%20and%20host%20names.md).

See [QR labels and scanning](../topics/QR%20labels%20and%20scanning.md), [Locations](../topics/Locations.md).
