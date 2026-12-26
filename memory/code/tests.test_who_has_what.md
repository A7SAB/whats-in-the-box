---
generated: true
kind: test
app: tests
tags: [code/test]
---

# tests.test_who_has_what

Taking things, giving them to people, what belongs to a person, and who may see the names.

File: `src/tests/test_who_has_what.py`, 603 lines.

## WhoHasWhat




## Taking



- for yourself
- for somebody else
- given out leaves the lists
- a part given out leaves the rest
- consumables are only counted down
- several at once and undo
- undo is only for the one who took it
- low stock counts what is here

## PuttingBack



- a part to another place
- in a new place
- anybody may put back what they find
- putting in what you took is not counted twice
- scanning shows what belongs here

## PassingOn



- to a colleague
- i have it now
- closing keeps the history

## Names

“Used by someone”, wherever the names could show.

- hidden from everybody else
- a search for a name gives nothing away
- messages hide them too
- shown to those who should know and to the person
- ordinary report
- report on who has what
- view permission alone

## Owned



- registering your own
- managers find what belongs to others
- adding your own needs no place
- things that are only counted or labelled
- owners neither take nor put back
- from the owner to a colleague and back
- borrowed from the shelf and given to the owner
- an administrator corrects what somebody registered
- older entries of owners are closed
- found by a new name
- a model with only personal things is not missing
- nobody claims what is registered
- only the owner and managers touch it
- a counted thing of somebody is followed too
- same model as the company has
- label names the owner
- not for everybody with a phone
- what somebody leaves behind
- csv

## Upgrade



- roles
- an older loan still works

## Connections

- **Uses:** [accounts.models](accounts.models.md), [accounts.services](accounts.services.md), [audit.models](audit.models.md), [core.actor](core.actor.md), [documents.models](documents.models.md), [inventory.csv_io](inventory.csv_io.md), [inventory.models](inventory.models.md), [inventory.own_loans](inventory.own_loans.md), [inventory.search](inventory.search.md), [inventory.services](inventory.services.md), [tests.helpers](tests.helpers.md)
