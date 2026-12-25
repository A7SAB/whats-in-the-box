---
generated: true
kind: module
app: core
tags: [code/module]
---

# core.views

No description in the file. 26 functions and classes.

File: `src/core/views.py`, 402 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `healthz(request)` | For the container health check. Says nothing about the installation. |  | 38 |
| `dashboard(request)` |  |  | 83 |
| `appearance(request)` |  |  | 112 |
| `switch_mode(request)` | The light/dark button in the top bar. |  | 132 |
| `administration(request)` |  |  | 157 |
| `admin_pages(can)` |  | [core.templatetags.ui](core.templatetags.ui.md) | 162 |
| `logo(request)` | The site's own logo. Public, because the sign-in page shows it. |  | 185 |
| `settings_page(request)` |  |  | 200 |
| `address_ok(request)` | The proxy asks this before it makes a certificate for a name. |  | 237 |
| `backups_page(request)` |  |  | 243 |
| `inventory_backup(request)` | Part A: the whole inventory, readable and restorable. |  | 264 |
| `config_backup(request)` | Part B: users, roles and settings, encrypted. |  | 276 |
| `restore_upload(request)` | Check an uploaded backup from start to finish. Nothing changes yet. |  | 299 |
| `restore_confirm(request, pk)` |  |  | 342 |
| `backup_download(request, name)` |  |  | 368 |
| `forbidden(request, exception=None)` |  |  | 383 |
| `not_found(request, exception=None)` |  |  | 388 |
| `csrf_failure(request, reason='')` |  |  | 393 |
| `server_error(request)` |  |  | 399 |

Only used inside: `_shelves`, `_change_logo`, `_keep_old_address`, `_full_control`, `_stamp`, `_park`, `_error`.


## Connections

- **Uses:** [accounts.forms](accounts.forms.md), [accounts.models](accounts.models.md), [accounts.throttle](accounts.throttle.md), [accounts.twofactor](accounts.twofactor.md), [audit.log](audit.log.md), [core.address](core.address.md), [core.appearance](core.appearance.md), [core.archives](core.archives.md), [core.backups](core.backups.md), [core.forms](core.forms.md), [core.models](core.models.md), [core.web](core.web.md), [inventory.attention](inventory.attention.md), [inventory.models](inventory.models.md), [inventory.uploads](inventory.uploads.md)
- **Used by:** [core.templatetags.ui](core.templatetags.ui.md)
- **Tests that touch it:** [tests.test_attention](tests.test_attention.md)
