---
kind: history
date: 2026-12-25
type: change
version: next
summary: Models have versions, attributes, condition labels, alerts and templates of their own, and there is a page for what needs attention.
tags: [history]
---

# Models are modular

**Why it was wanted:** every color of a filament was a model of its own, so one could run out unnoticed. People also wanted their own attributes and labels, things that are only “there, running low or none”, ready-made settings, and a catalogue without empty models.

**What was done:**
- Settings for each model: only a label, a count or each piece; attributes; versions with their own count; condition labels; a low alert for everything, each version or one place; coming back; batches; regular checks.
- Templates, with parts that can be locked, and the permission “Manage templates” for administrators and inventory managers.
- “Needs attention” and a shopping list. Empty models and categories are hidden.
- Similar models can be combined into versions of one.
- Packs have format 2, and the eight that come with it use versions. CSV has six new columns.

**Old data:** migration 0018 turns models that never had a record into templates, and leaves all others alone. The same step runs when an inventory backup from before is restored. Each is in the audit log.

**Checked with** a full backup made by the real version 1.6.1, restored with this one, and a database with 20,000 items, where all migrations took 2.5 seconds. Records, places, loans and label codes were the same. Not tried: real phones, and the update in containers.

**Watch out:** `upgrade_to_1_7.py` is shared by the migration and the restore, and must not change later. A model without any record in a new installation stays a model; only the upgrade makes templates.

**See:** [Settings of a model](../topics/Settings%20of%20a%20model.md), [Templates for new models](../topics/Templates%20for%20new%20models.md), [Needs attention](../topics/Needs%20attention.md), [Settings belong to a model](../decisions/Settings%20belong%20to%20a%20model.md), [Templates are copied](../decisions/Templates%20are%20copied.md), [inventory.upgrade_to_1_7](../code/inventory.upgrade_to_1_7.md)
