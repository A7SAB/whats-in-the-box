---
kind: topic
tags: [topic/inventory]
---

# Settings of a model

Everything about a model that somebody can choose, besides what it is called. In the code this is a *setup*: a dict made by `clean_setup` in [inventory.setups](../code/inventory.setups.md), the only place that decides what is allowed. A model keeps it spread over its tables; a [template](Templates%20for%20new%20models.md) keeps it as JSON.

| Setting | In the code | Good to know |
| --- | --- | --- |
| How to keep track | `Product.follow` | Only a label, a count, or each piece. Empty `tracking` follows the category |
| Comes back | `comes_back` | Empty means: pieces do, counted things don't. Hammers can be counted and still come back |
| Low alert | `alert_on`, `low_stock_at`, `alert_scope`, `alert_place` | For everything together, for each version, or for one place with all that is inside it |
| Condition labels | `conditions` | People write their own. Each means fine, low or none, may stop taking, and may not count for the alert |
| Attributes | `ProductAttribute` | The name and kind come from one shared list, [Table Attribute](../code/Table%20Attribute.md). The choices don't |
| Batches, checks | `batches`, `expiry_days`, `check_days` | |

## Attributes and versions

An attribute is on one of three levels: the same for the whole model, different for each piece, or it **makes versions** (“can differ, each counted apart”). Each version ([Table Variant](../code/Table%20Variant.md)) has its own count and can have its own alert. Any number of attributes can do that.

On the screen an attribute is a “detail”, and nobody reads the word version: a line says what is different, such as “Length 2m”.

- A new attribute needs “Manage categories and groups”; filling one in needs “Change items”.
- People add them while they add stock: `add_details` in the setups. What is there already gets the old value, or stays without a version, which is shown as “not known”.
- `required` means “always ask”. A version keeps only the answers that were given, so an optional one can be missing. All answers missing means no version.
- Versions are found by their values (`version_for`), never by their name. The name is made from the values, and says “Label: value” if two would be the same.
- A kind that doesn't fit gives way: `make_room` turns a number or yes/no into a text when somebody types `12m`. A date stays a date. A kind that somebody chose in the settings is kept as it is.
- From “the same for all” to “can differ”: the old answer goes to all stock (`_change_level`, `_fill_in`). The other way only while nothing is filled in.
- Its list of choices belongs to the model (`ProductAttribute.choices`). What is typed for one item is never offered for another. What exists is offered too (`used_values`), also when it isn't in the list.
- An attribute that is removed from a model is only switched off (`is_off`). What was filled in comes back when it is added again.
- `Item.extra` holds the values for a piece, under the number of a category's extra detail or under `a12` for an attribute. `piece_fields()` gives both.

## One record for each version, condition and batch

A counted model has a separate `Item` for each combination. “2 of the 5 are used now” moves 2 to the record with that label (`set_condition`), which is made if needed. All of them at once keeps the record, so its printed label stays right.

## Only a label

Nobody counts, but there is still a `Stock` row with 1 or 0, so that places, searching and reports work. `_settle_label` keeps the label and that number telling the same story. Taking and adding a number are refused.

## Watch out

- Never look for a label by its name in the code, only by its meaning.
- Ask `product.by_piece` and `product.serial_rule`, not the category.
- A number to warn at on a version does nothing while the alert counts everything together.

Alerts, dates and checks: [Needs attention](Needs%20attention.md). Why: [Settings belong to a model](../decisions/Settings%20belong%20to%20a%20model.md). Form: [inventory.setup_form](../code/inventory.setup_form.md). Tests: [tests.test_setups](../code/tests.test_setups.md), [tests.test_adding_and_using](../code/tests.test_adding_and_using.md).
