---
generated: true
kind: test
app: tests
tags: [code/test]
---

# tests.test_models_and_loans

Categories, models and pieces: what is asked for, how pieces are added, found, split and grouped, and lending.

File: `src/tests/test_models_and_loans.py`, 506 lines.

## LaptopTestCase

A category where an administrator made everything strict.


## CategoryDecides



- only the name is needed by default
- an administrator can demand more
- serial numbers are unique and a piece is one
- a new rule does not block old items
- requiring serial numbers later checks what is there
- counted categories have no serial numbers
- removing a detail keeps items editable
- moving a model carries its details
- scanned in things never need anything

## Pieces



- five at once get numbers and the first serials
- mistakes add nothing
- a number is never used again
- counted things are topped up
- the same details are one model
- shared details change for all
- scanning a piece into a box moves it
- split keeps the label and the places
- split leaves what is lent
- sorting a scanned in thing into a model
- deleting a model deletes everything in it

## Pages

The same things through the browser.

- add five then five more
- without any
- problems are explained
- new category group and location on the way
- a mistake leaves nothing behind
- only with the permission
- links fill in the form
- edit one of several
- edit the only one changes the model too
- opening a scanned in thing and saving sorts it
- model pages
- split and groups from the browser
- replacing and removing a picture

## CombinedFilters



- all of them together
- a row shows only what matches
- missing serial numbers only where they belong
- low stock belongs to the model
- saved filters are personal and tidy

## PiecesInSpreadsheets



- round trip
- a simple file is enough

## Lending



- lend and return
- limits
- a lent device is still the only one
- overdue shows on the dashboard

## Connections

- **Uses:** [audit.models](audit.models.md), [core.actor](core.actor.md), [inventory.csv_io](inventory.csv_io.md), [inventory.models](inventory.models.md), [inventory.search](inventory.search.md), [inventory.services](inventory.services.md), [tests.helpers](tests.helpers.md)
- **Tests that touch it:** [tests.test_archives](tests.test_archives.md), [tests.test_data_in_and_out](tests.test_data_in_and_out.md)
