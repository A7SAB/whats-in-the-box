---
generated: true
kind: test
app: tests
tags: [code/test]
---

# tests.test_data_in_and_out

Everything that brings data in and out since models got versions, labels and templates: the update of an
existing inventory, its backups, packs and spreadsheets. The fixtures of 1.6 were made by 1.6.1, with invented contents.

File: `src/tests/test_data_in_and_out.py`, 748 lines.

## TheUpgrade



- what has or had a record stays exactly as it is
- the others become templates with all they had
- the settings are complete
- names are unique in a category and fit
- a saved filter looks for the name from now on

## TheMigration

The step itself on a filled database. A real update from 1.6.1 was tried by hand as well.

- only empty models change
- running it again changes nothing

## Archives



- one of 1 6
- the backup and the update give the same
- older ones get the ready made templates too
- an incomplete one changes nothing
- there and back with everything that is new
- an older application refuses it

## NewerPacks



- strict
- version 1 has none of it
- a model with versions
- a newer list offers the new versions
- what was there before versions is marked
- a suggestion that became a template is here
- a pack that was stored by 1 6
- templates
- an attribute of another kind is said before
- share and add somewhere else
- the file of a pack gives the same pack
- ready packs have families
- nothing is half added

## Spreadsheets



- there and back
- into an empty inventory
- versions and labels need create missing
- each kind of amount is changed by itself
- an old file never guesses
- the first time that a file says which version it is
- new models
- only a label
- a piece gets another condition
- the export of 1 6 goes over the updated inventory
- the example file can be imported
- cells stay text
- who may

## CommandLine



- versions and conditions

## Connections

- **Uses:** [audit.models](audit.models.md), [core.actor](core.actor.md), [core.archives](core.archives.md), [inventory.alerts](inventory.alerts.md), [inventory.csv_io](inventory.csv_io.md), [inventory.models](inventory.models.md), [inventory.packs](inventory.packs.md), [inventory.ready_templates](inventory.ready_templates.md), [inventory.services](inventory.services.md), [inventory.setups](inventory.setups.md), [inventory.upgrade_to_1_7](inventory.upgrade_to_1_7.md), [tests.helpers](tests.helpers.md), [tests.test_archives](tests.test_archives.md), [tests.test_models_and_loans](tests.test_models_and_loans.md), [tests.test_packs](tests.test_packs.md)
