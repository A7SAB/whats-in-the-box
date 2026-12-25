---
kind: history
date: 2026-12-25
type: change
version: next
summary: “Add item” asks what, where and how many, and people can add details such as a length at any time, as many as they like.
tags: [history]
---

# Adding items is simpler

**What was wrong:**
- It wasn't clear whether a chosen model or template would be added to, or started again.
- An attribute “Length” couldn't be a text, because the name existed as a number and took that kind over without a word. So `12m` was impossible.
- Without a quantity, the page was left without adding anything, and without a warning.
- Things with different attributes looked the same in the catalogue.
- Worst of all: a 12m cable that was added with the name of a 2m one went into the count of the 2m one, and the 12m was gone.
- Only two attributes could make versions, and they had to be decided beforehand.

**What was done:**
- “Add item” has two steps. First the category and the name, with “In your list already” apart from “Not in your list yet”. Then the details that are asked, the place, the quantity, the owner, and required serial numbers. The rest is folded away.
- “Add a detail” on that page and on “Edit”. The old stock gets a value of its own, or stays “not known”.
- “Always ask” for each detail. Any number of details. Versions are compared by their values.
- When a template is used with a name that is there already, its answers that differ become details (`_carry_over`), or the page says why not. Nothing that was typed is dropped.
- A number becomes a text when somebody types something else. A kind that was chosen in the settings is kept.
- A missing place or quantity is a mistake that is named, also without JavaScript.
- The catalogue has a line for each kind that says what is different. “Edit” changes all lines of an item on one page.
- Adding doesn't make templates any more.

**Old data:** migration 0019 only marks the attributes that make versions as “always ask”, in models and templates, because that is how they worked. The same step runs when an older inventory backup is restored. Records, places, amounts, label codes and versions stay the same: this was compared before and after on the inventory backup from 1.6.

**Tried and dropped:** a new look for the page, and typing everything in one sentence.

**Watch out:** the lookup of a version by its name would mix up “10” of one detail with “10” of another. Always use `version_for`.

**See:** [Settings of a model](../topics/Settings%20of%20a%20model.md), [Details instead of templates](../decisions/Details%20instead%20of%20templates.md), [inventory.adding](../code/inventory.adding.md), [inventory.editing](../code/inventory.editing.md), [inventory.setups](../code/inventory.setups.md), [tests.test_details](../code/tests.test_details.md)
