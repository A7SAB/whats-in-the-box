---
kind: topic
tags: [topic/inventory]
---

# Groups and saved filters

**A group** collects things from any category, such as “Spares” or “New branch kit”. Something can be in several groups, or in none. Groups are attached to items, not to models. Deleting one leaves its items. Until 1.3 a group belonged to one category; see [Upgrade from 1.3 to 1.4](../project/Upgrade%20from%201.3%20to%201.4.md).

**A saved filter** is the part of the catalogue's address after the “?”, cleaned. It is personal, at most 30 for each person.

Tables: [Table Group](../code/Table%20Group.md), [Table SavedFilter](../code/Table%20SavedFilter.md). Code: `change_groups` and `save_filter` in [inventory.services](../code/inventory.services.md), the filters in [inventory.views](../code/inventory.views.md). See [Search](Search.md).
