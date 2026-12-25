---
generated: true
kind: module
app: documents
tags: [code/module]
---

# documents.models

No description in the file. 2 functions and classes.

File: `src/documents/models.py`, 58 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| [class Document](Table%20Document.md) | A finished PDF, kept for a day so that preview, print and email all use the same file. | [documents.services](documents.services.md), [documents.views](documents.views.md) | 7 |
| [class OutgoingEmail](Table%20OutgoingEmail.md) | An email waiting for the mail container, which is the only one that can reach a mail server. | [core.backups](core.backups.md), [documents.management.commands.run_mailer](documents.management.commands.run_mailer.md), [documents.services](documents.services.md), [documents.views](documents.views.md) | 31 |


## Connections

- **Uses:** nothing else in the project
- **Used by:** [core.backups](core.backups.md), [documents.management.commands.run_mailer](documents.management.commands.run_mailer.md), [documents.services](documents.services.md), [documents.views](documents.views.md)
- **Tests that touch it:** [tests.test_documents](tests.test_documents.md), [tests.test_system](tests.test_system.md), [tests.test_who_has_what](tests.test_who_has_what.md)
