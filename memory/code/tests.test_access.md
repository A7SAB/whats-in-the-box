---
generated: true
kind: test
app: tests
tags: [code/test]
---

# tests.test_access

Who can reach what. Every URL in the application must be covered here.

File: `src/tests/test_access.py`, 260 lines.

## EveryAddress



- the lists above are complete
- nothing is visible without signing in
- view only
- standard user
- standard users lack exactly the administrative permissions
- inventory manager
- viewers see no buttons they cannot use
- forms need a csrf token

## ServicesCheckToo

The rules hold even if a view forgets to check.

- viewer cannot change anything

## Escalation

Nobody can give away, or take over, more access than they have.

- user manager cannot reach administrators
- user manager can do the job
- role manager cannot create a stronger role
- nobody changes their own access
- last administrator is protected
- administrator role is fixed
- extra permission takes effect
- taking scanning away from a role
- settings form saves and is audited

## UpgradeFromFirstVersion



- untouched roles are widened
- label printing carries over
- roles an administrator changed are left alone

## Connections

- **Uses:** [accounts.capabilities](accounts.capabilities.md), [accounts.models](accounts.models.md), [accounts.services](accounts.services.md), [core.actor](core.actor.md), [core.backups](core.backups.md), [core.models](core.models.md), [inventory.arranging](inventory.arranging.md), [inventory.models](inventory.models.md), [inventory.services](inventory.services.md), [tests.helpers](tests.helpers.md)
