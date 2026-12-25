---
kind: topic
tags: [topic/inventory]
---

# Templates for new models

A template is a saved set of [settings](Settings%20of%20a%20model.md) to start a new model from. It can also fill in the name, brand, numbers, unit, description and picture. It never holds a quantity, place, serial number or person. On the page “Add item”, one for the chosen category is a name under “Not in your list yet”. Those for every category are folded under “Start from a template”, with what they ask.

- It is **copied** when a model is made, and never read again. So changing or deleting one leaves the models alone. `Product.template` only remembers where it came from.
- Parts can be **locked**. The lock is copied too (`Product.locks`), and only somebody with “Manage templates” can change such a part.
- “Save these settings as a template” makes one from a model (`template_from`). Adding something never makes one: the item itself remembers what to ask.
- The pages are together: “Categories and templates” ([inventory.views](../code/inventory.views.md), `categories`). `/manage/templates/` only leads there. Who may add items has “Use” beside each.
- One for every category says what kind something is, not which thing. So its own name is never filled in as the name of the item: `what_is_it` in [inventory.adding](../code/inventory.adding.md).
- It belongs to a category or to every category. A category with templates can't be deleted.
- Six come with the application: [inventory.ready_templates](../code/inventory.ready_templates.md). They are ordinary templates, so they can be changed.
- Everything in a template is found by people who only add things: saving one also makes its attributes.

Why: [Templates are copied](../decisions/Templates%20are%20copied.md). Pages: [inventory.template_views](../code/inventory.template_views.md). Table: [Table Template](../code/Table%20Template.md). Tests: [tests.test_setups](../code/tests.test_setups.md), [tests.test_setup_pages](../code/tests.test_setup_pages.md).
