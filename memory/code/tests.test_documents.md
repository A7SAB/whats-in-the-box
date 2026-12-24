---
generated: true
kind: test
app: tests
tags: [code/test]
---

# tests.test_documents

No description in the file. 6 functions and classes.

File: `src/tests/test_documents.py`, 335 lines.

## LabelGeometry



- every allowed size stays on the paper
- text is shortened rather than cut off
- ready made sizes are allowed
- sizes outside the limits are refused

## Labels



- paper is always a4
- smallest label can be scanned
- strips grow with their text
- narrowest strip can be scanned
- strip without a code may be narrower
- copies and used labels
- too many
- item labels
- page shows a preview and remembers the size

## Preview



- pages can be asked for at the same time

## Reports



- no logo and the details line is a choice
- each category gets its own columns
- ticked details decide the contents
- a4 in both directions and every option
- group by location counts each place
- long reports run over several pages with headings
- pick then preview
- documents belong to their maker
- view only accounts cannot
- old documents are removed
- nothing but fonts can be loaded

## Email



- the web side only queues
- bad recipients
- header injection
- allowed domains
- hourly limit
- retry then give up
- wrong password is not retried
- without a mail server

## Connections

- **Uses:** [audit.models](audit.models.md), [core.actor](core.actor.md), [core.models](core.models.md), [documents.forms](documents.forms.md), [documents.management.commands.run_mailer](documents.management.commands.run_mailer.md), [documents.models](documents.models.md), [documents.paper](documents.paper.md), [documents.render](documents.render.md), [documents.reports](documents.reports.md), [documents.services](documents.services.md), [inventory.models](inventory.models.md), [inventory.services](inventory.services.md), [tests.helpers](tests.helpers.md)
