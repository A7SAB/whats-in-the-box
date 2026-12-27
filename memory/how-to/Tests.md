---
kind: how-to
tags: [how-to]
---

# Tests

576 tests, on a real PostgreSQL. They need no internet.

| File | About |
| --- | --- |
| [tests.test_access](../code/tests.test_access.md) | Every address as every role. A new page fails here until it is in the lists |
| [tests.test_inventory](../code/tests.test_inventory.md) | Items, search, uploads, CSV, scanning, the audit log, two people at once |
| [tests.test_models_and_loans](../code/tests.test_models_and_loans.md) | Categories, pieces, splitting, lending |
| [tests.test_who_has_what](../code/tests.test_who_has_what.md) | Taking, giving back, hidden names, owners |
| [tests.test_labels_in_public](../code/tests.test_labels_in_public.md) | What a label shows without an account |
| [tests.test_places_and_address](../code/tests.test_places_and_address.md) | Three levels of places, the address |
| [tests.test_locations_together](../code/tests.test_locations_together.md) | Several places or items at once, and Undo |
| [tests.test_packs](../code/tests.test_packs.md) | Packs, and whether the guide and the skill match the code |
| [tests.test_documents](../code/tests.test_documents.md) | Paper sizes, codes read back, email |
| [tests.test_archives](../code/tests.test_archives.md) | Partial backups |
| [tests.test_limits](../code/tests.test_limits.md) | How long texts may be, on every way in |
| [tests.test_system](../code/tests.test_system.md) | Themes, headers, command line, complete backups |
| [tests.test_auth](../code/tests.test_auth.md) | Passwords, two-step, remembered phones |
| [tests.test_admin_pages](../code/tests.test_admin_pages.md) | Administration from start to finish |
| [tests.test_upgrade](../code/tests.test_upgrade.md) | From 1.2 and 1.3, with real old backups in `tests/fixtures` |

Start from `AppTestCase` in [tests.helpers](../code/tests.helpers.md): it has one person for each role, a category, a shelf and a box. What was tested by hand is in [Decisions behind the code](../../docs/decisions.md).
