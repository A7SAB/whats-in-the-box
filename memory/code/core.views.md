---
generated: true
kind: module
app: core
tags: [code/module]
---

# core.views

No description in the file. 25 functions and classes.

File: `src/core/views.py`, 385 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `healthz(request)` | For the container health check. Says nothing about the installation. |  | 36 |
| `dashboard(request)` |  |  | 71 |
| `appearance(request)` |  |  | 98 |
| `switch_mode(request)` | The light/dark button in the top bar. |  | 118 |
| `administration(request)` |  |  | 143 |
| `logo(request)` | The site's own logo. Public, because the sign-in page shows it. |  | 168 |
| `settings_page(request)` |  |  | 183 |
| `address_ok(request)` | The proxy asks this before it makes a certificate for a name. |  | 220 |
| `backups_page(request)` |  |  | 226 |
| `inventory_backup(request)` | Part A: the whole inventory, readable and restorable. |  | 247 |
| `config_backup(request)` | Part B: users, roles and settings, encrypted. |  | 259 |
| `restore_upload(request)` | Check an uploaded backup from start to finish. Nothing changes yet. |  | 282 |
| `restore_confirm(request, pk)` |  |  | 325 |
| `backup_download(request, name)` |  |  | 351 |
| `forbidden(request, exception=None)` |  |  | 366 |
| `not_found(request, exception=None)` |  |  | 371 |
| `csrf_failure(request, reason='')` |  |  | 376 |
| `server_error(request)` |  |  | 382 |

Only used inside: `_shelves`, `_change_logo`, `_keep_old_address`, `_full_control`, `_stamp`, `_park`, `_error`.


## Connections

- **Uses:** [accounts.forms](accounts.forms.md), [accounts.models](accounts.models.md), [accounts.throttle](accounts.throttle.md), [accounts.twofactor](accounts.twofactor.md), [audit.log](audit.log.md), [core.address](core.address.md), [core.appearance](core.appearance.md), [core.archives](core.archives.md), [core.backups](core.backups.md), [core.forms](core.forms.md), [core.models](core.models.md), [core.web](core.web.md), [inventory.models](inventory.models.md), [inventory.uploads](inventory.uploads.md)
- **Used by:** [core.templatetags.ui](core.templatetags.ui.md)
