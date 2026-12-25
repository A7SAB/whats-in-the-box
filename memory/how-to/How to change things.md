---
kind: how-to
tags: [how-to]
---

# How to change things

**A new page**
1. A view with `@needs(...)`, an address in `urls.py`, a template.
2. Put its name in the lists of [tests.test_access](../code/tests.test_access.md). The test fails until you do.
3. No inline style or script. Look at 320 and 390 px, with the largest text and in the dark.

**A new rule or change to data**: a function in the right `services.py`, following [Services and the Actor](../system/Services%20and%20the%20Actor.md).

**A new permission**
1. Add it to [accounts.capabilities](../code/accounts.capabilities.md).
2. Decide on `REMEMBERED` and the default roles.
3. Write a migration for the built-in roles of existing installations. `0004_who_has_what` in accounts is an example.

**A new action in the audit log**: add it to `ACTIONS` in [audit.log](../code/audit.log.md). A new word before the dot also needs a place in [audit.sections](../code/audit.sections.md).

**A new icon**: add the Lucide name to [inventory.icons](../code/inventory.icons.md), then `python manage.py build_assets --icons path/to/lucide-static/icons`. Also list it in [the guide on packs](../../wiki/reference/pack-format.md).

**A new theme or font**: [core.appearance](../code/core.appearance.md), then `python manage.py build_assets`.

**A new setting**: a field in [Table SiteSettings](../code/Table%20SiteSettings.md), the form in [core.forms](../code/core.forms.md), and a migration. It goes into the configuration backup by itself, unless you add it to `OWN_TO_SERVER` in [core.archives](../code/core.archives.md).

**A new table in the inventory**: also in `MODELS` in [core.archives](../code/core.archives.md), or backups of the inventory miss it.

**A new detail that should be found**: [inventory.search](../code/inventory.search.md), with a trigram index.

**A new ready-made pack**: a file in `src/inventory/ready_packs`. No brands, people or part numbers. The tests check it.

**A newer library**: `./scripts/lock-deps.sh`, then test.

**When it is done**: update the note on the subject here, [the page in the wiki](How%20to%20keep%20the%20wiki.md) if people see something different, [write the history](How%20to%20write%20history.md), and run `python memory/refresh.py`.
