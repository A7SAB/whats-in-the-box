---
generated: true
kind: test
app: tests
tags: [code/test]
---

# tests.test_archives

The two partial backups: made, damaged, moved to another server, and restored.

File: `src/tests/test_archives.py`, 390 lines.

## InventoryArchive



- spreadsheet inside is complete
- restore brings back exactly what was there
- restoring twice gives the same
- people who do not exist here are left blank
- damaged or altered files change nothing
- damage inside the compressed data
- only inventory tables can be written
- a failure half way changes nothing
- permissions

## ConfigArchive



- nothing readable in the file
- everything comes back
- people sign in with the old password and codes
- two step sign in survives a move to another server
- onto a fresh server
- whoever restores is not locked out
- wrong passphrase and damage
- a backup without an active administrator is refused
- swapped names and addresses
- only full administrators

## RestoreInTheBrowser



- inventory needs check password and confirmation
- configuration is parked encrypted
- bad passphrases and files
- another persons restore cannot be confirmed

## NameAndLogo



- change name and logo
- logo must be a picture
- standard logo files

## Connections

- **Uses:** [accounts.models](accounts.models.md), [accounts.services](accounts.services.md), [accounts.twofactor](accounts.twofactor.md), [audit.models](audit.models.md), [core.actor](core.actor.md), [core.archives](core.archives.md), [core.models](core.models.md), [inventory.models](inventory.models.md), [inventory.services](inventory.services.md), [tests.helpers](tests.helpers.md), [tests.test_models_and_loans](tests.test_models_and_loans.md)
- **Tests that touch it:** [tests.test_data_in_and_out](tests.test_data_in_and_out.md)
