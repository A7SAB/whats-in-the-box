---
generated: true
kind: test
app: tests
tags: [code/test]
---

# tests.test_setups

No description in the file. 9 functions and classes.

File: `src/tests/test_setups.py`, 346 lines.

## SetupRules



- an empty setup is complete
- ready made templates are written out
- each wrong part is named
- only a label gets simple labels and needs one for none
- a renamed label keeps its id

## ModularCase




## Templates



- a model from a template has a copy of its settings
- a required attribute is asked for
- locked settings
- managing needs the permission
- clone archive and delete
- somebody else changed it
- saving a model as a template
- only shared details are kept

## Attributes



- a new one needs the permission and an old one does not
- the same name with another kind
- a new value joins the list
- what was filled in survives switching off

## Versions



- each has its own amount
- the attribute stays while there are versions
- a used version is not deleted
- combining similar models

## Conditions



- some of an amount
- all of them keeps the record
- viewers may not
- used ones do not count for the alert
- a deleted label falls back
- a label that stops taking

## OnlyALabel



- nobody counts
- running low and none
- putting and adding
- from a count to a label

## PlaceAlerts



- refill or buy
- changes are in the log

## Connections

- **Uses:** [accounts.models](accounts.models.md), [audit.models](audit.models.md), [core.actor](core.actor.md), [inventory.alerts](inventory.alerts.md), [inventory.models](inventory.models.md), [inventory.ready_templates](inventory.ready_templates.md), [inventory.services](inventory.services.md), [inventory.setups](inventory.setups.md), [tests.helpers](tests.helpers.md)
- **Tests that touch it:** [tests.test_attention](tests.test_attention.md)
