---
generated: true
kind: test
app: tests
tags: [code/test]
---

# tests.helpers

No description in the file. 2 functions and classes.

File: `src/tests/helpers.py`, 78 lines.

## AppTestCase




## KeepsAuditTrigger

For TransactionTestCase, which empties tables with TRUNCATE; the audit log refuses that.


## Connections

- **Uses:** [accounts.models](accounts.models.md), [accounts.services](accounts.services.md), [core.actor](core.actor.md), [inventory.models](inventory.models.md), [inventory.services](inventory.services.md)
- **Tests that touch it:** [tests.test_access](tests.test_access.md), [tests.test_adding_and_using](tests.test_adding_and_using.md), [tests.test_admin_pages](tests.test_admin_pages.md), [tests.test_archives](tests.test_archives.md), [tests.test_attention](tests.test_attention.md), [tests.test_auth](tests.test_auth.md), [tests.test_data_in_and_out](tests.test_data_in_and_out.md), [tests.test_details](tests.test_details.md), [tests.test_documents](tests.test_documents.md), [tests.test_inventory](tests.test_inventory.md), [tests.test_labels_in_public](tests.test_labels_in_public.md), [tests.test_limits](tests.test_limits.md), [tests.test_locations_together](tests.test_locations_together.md), [tests.test_models_and_loans](tests.test_models_and_loans.md), [tests.test_packs](tests.test_packs.md), [tests.test_places_and_address](tests.test_places_and_address.md), [tests.test_setup_pages](tests.test_setup_pages.md), [tests.test_setups](tests.test_setups.md), [tests.test_system](tests.test_system.md), [tests.test_upgrade](tests.test_upgrade.md), [tests.test_who_has_what](tests.test_who_has_what.md)
