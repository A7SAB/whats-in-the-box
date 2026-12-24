---
generated: true
kind: module
app: accounts
tags: [code/module]
---

# accounts.views

No description in the file. 22 functions and classes.

File: `src/accounts/views.py`, 371 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `login_view(request)` |  |  | 72 |
| `login_code(request)` |  |  | 109 |
| `logout_view(request)` |  |  | 138 |
| `confirm(request)` | Turn a remembered device's limited session into a full one. |  | 150 |
| `my_devices(request)` |  |  | 182 |
| `device_remove(request, pk)` |  |  | 187 |
| `password_change(request)` |  |  | 199 |
| `two_factor(request)` |  |  | 220 |
| `users(request)` |  |  | 262 |
| `user_new(request)` |  |  | 275 |
| `user_edit(request, pk)` |  |  | 290 |
| `user_active(request, pk)` |  |  | 311 |
| `user_password(request, pk)` |  |  | 322 |
| `user_reset_2fa(request, pk)` |  |  | 335 |
| `roles(request)` |  |  | 346 |
| `role_form(request, pk=None)` |  |  | 351 |
| `role_delete(request, pk)` |  |  | 368 |

Only used inside: `_next`, `_finish_login`, `_visitor`, `_wait_message`, `_role_help`.


## Connections

- **Uses:** [accounts.backends](accounts.backends.md), [accounts.capabilities](accounts.capabilities.md), [accounts.devices](accounts.devices.md), [accounts.forms](accounts.forms.md), [accounts.models](accounts.models.md), [accounts.services](accounts.services.md), [accounts.throttle](accounts.throttle.md), [accounts.twofactor](accounts.twofactor.md), [audit.log](audit.log.md), [core.actor](core.actor.md), [core.models](core.models.md), [core.web](core.web.md)
