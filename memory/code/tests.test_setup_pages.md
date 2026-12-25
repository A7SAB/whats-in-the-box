---
generated: true
kind: test
app: tests
tags: [code/test]
---

# tests.test_setup_pages

The editor for settings, on the page of one model and in templates, and the list of templates.

File: `src/tests/test_setup_pages.py`, 405 lines.

## EditorCase




## Editor



- nothing changes when nothing is touched
- a page without the editor changes nothing
- buttons for rows lose nothing
- a row that was added but not used is ignored
- labels keep their id and follow the order on the page
- an empty new row is ignored and a half one is not
- wrong input is shown at its part
- choices
- choosing a known attribute takes its kind
- a new attribute needs the permission
- locked parts keep what they have

## ModelSettings



- change settings and values
- wrong values are shown and nothing is lost
- the place of the alert
- two people at the same time
- adding a row saves nothing
- locked parts say why
- save as a template
- names are escaped

## TemplatePages



- the list
- who only manages templates finds them
- add one for a category
- add one
- adding a row does not ask for the name yet
- editing a used one leaves the items alone
- a choice alone is saved too
- two people at the same time
- the picture goes along
- clone archive restore and delete
- only for who manages templates

## Connections

- **Uses:** [accounts.models](accounts.models.md), [core.actor](core.actor.md), [inventory.models](inventory.models.md), [inventory.setup_form](inventory.setup_form.md), [inventory.setups](inventory.setups.md), [tests.helpers](tests.helpers.md)
