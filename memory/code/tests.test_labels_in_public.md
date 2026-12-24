---
generated: true
kind: test
app: tests
tags: [code/test]
---

# tests.test_labels_in_public

Looking without an account, and what the label page says.

File: `src/tests/test_labels_in_public.py`, 131 lines.

## LookingWithoutAnAccount



- shows names and quantities and nothing else
- pieces are added up without their numbers
- doing anything needs an account
- numbers cannot be tried out
- signed in people get the full page
- a remembered phone goes straight to the buttons
- can be switched off
- archived places are not shown
- labels page warns about addresses that change
- first visit explains that there is no default account

## AnItemWithoutAnAccount

What anybody sees who scans the label on a thing.

- says what it is and no more
- not who has it
- doing anything needs an account
- only with the code on the label
- signed in people get the full page
- can be switched off
- archived things are not shown

## Connections

- **Uses:** [accounts.models](accounts.models.md), [core.models](core.models.md), [documents.services](documents.services.md), [inventory.models](inventory.models.md), [inventory.services](inventory.services.md), [tests.helpers](tests.helpers.md)
