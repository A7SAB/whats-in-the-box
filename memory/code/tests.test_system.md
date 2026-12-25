---
generated: true
kind: test
app: tests
tags: [code/test]
---

# tests.test_system

Appearance, headers, command line, scheduler, backup and restore.

File: `src/tests/test_system.py`, 537 lines.

## Themes



- every palette is readable
- white icons on category colours
- generated files are current
- nothing loads from the internet

## Appearance



- choices are saved per person
- every theme and font renders
- layout switches earlier for larger text
- invalid choice is ignored
- administrators can fix one look

## Headers



- security headers
- pages have nothing inline
- error pages

## CommandLine



- users
- same rules as the browser
- items
- no password argument exists

## Schedule



- once a day with retry
- retention keeps the minimum
- download names cannot escape the folder

## BackupAndRestore

The real tools against the real test database.

- full cycle
- damaged backup changes nothing
- failure inside the database rolls back
- unsafe archive is refused
- partial restores by the scheduler
- partial backups on the command line
- browser request is carried out by the scheduler
- full backup through the browser
- somebody who is not in the backup is warned
- bad uploads change nothing
- only administrators restore a full backup
- a backup that cannot be brought up to date is undone
- an uploaded backup cannot start programs
- closed meanwhile
- old emails are not sent again

## Connections

- **Uses:** [accounts.models](accounts.models.md), [accounts.services](accounts.services.md), [accounts.twofactor](accounts.twofactor.md), [audit.models](audit.models.md), [core.appearance](core.appearance.md), [core.archives](core.archives.md), [core.backups](core.backups.md), [core.management.commands.build_assets](core.management.commands.build_assets.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [core.models](core.models.md), [documents.models](documents.models.md), [inventory.icons](inventory.icons.md), [inventory.models](inventory.models.md), [inventory.services](inventory.services.md), [tests.helpers](tests.helpers.md)
