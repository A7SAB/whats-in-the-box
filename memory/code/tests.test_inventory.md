---
generated: true
kind: test
app: tests
tags: [code/test]
---

# tests.test_inventory

No description in the file. 8 functions and classes.

File: `src/tests/test_inventory.py`, 481 lines.

## Items



- defaults are present
- add with only the basics
- mistakes are shown and nothing is saved
- edit moves to two locations
- conflicting edits are caught
- quantities never go below zero
- move keeps the total
- archive restore delete
- text is escaped

## Structure



- used entries cannot be deleted or archived
- deleting a group leaves its items
- an empty category can be deleted
- names are unique whatever the case
- category form

## Search



- every field
- filters
- location filter keeps the full total
- sorting
- odd input is harmless
- pages
- number shortcut opens the box

## Uploads



- photo is reencoded without metadata
- disguised files are refused
- files need a session and are sandboxed
- too large

## Csv



- round trip
- all or nothing with row numbers
- create missing and semicolons
- import cannot create categories without that permission
- excel files get a helpful answer
- export follows the filters

## Scanning



- boxes name themselves
- scan opens after signing in
- put take check by a standard user
- check notices a change made meanwhile
- unknown thing goes to unsorted
- live suggestions and bad numbers
- archived box accepts nothing
- adding boxes leads to their labels

## Audit



- before and after
- the database refuses changes
- failed change leaves no entry
- filters
- every action has a section
- sections and who
- days are apart
- long changes are folded
- a deleted group does not break the page
- an entry of another form is still shown

## Concurrency

Real parallel transactions, each on its own connection.

- parallel takes never oversell

## Connections

- **Uses:** [audit.log](audit.log.md), [audit.models](audit.models.md), [audit.sections](audit.sections.md), [core.actor](core.actor.md), [inventory.csv_io](inventory.csv_io.md), [inventory.models](inventory.models.md), [inventory.search](inventory.search.md), [inventory.services](inventory.services.md), [tests.helpers](tests.helpers.md)
