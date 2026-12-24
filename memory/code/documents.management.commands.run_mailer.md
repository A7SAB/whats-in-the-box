---
generated: true
kind: module
app: documents
tags: [code/module]
---

# documents.management.commands.run_mailer

Delivers queued emails. Runs in its own container, the only one with a way out.

File: `src/documents/management/commands/run_mailer.py`, 76 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `deliver_one()` | Send the next email that is due. Returns False when there is none. |  | 24 |
| `class Command(BaseCommand)` |  |  | 54 |


## Connections

- **Uses:** [audit.log](audit.log.md), [core.actor](core.actor.md), [documents.models](documents.models.md)
- **Tests that touch it:** [tests.test_documents](tests.test_documents.md)
