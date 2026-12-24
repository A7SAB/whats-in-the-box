---
generated: true
kind: module
app: accounts
tags: [code/module]
---

# accounts.throttle

Brute-force protection for the sign-in form and for two-step codes.

File: `src/accounts/throttle.py`, 75 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `login_limits(account, ip)` |  | [accounts.views](accounts.views.md) | 22 |
| `code_limits(user_id)` |  | [accounts.views](accounts.views.md), [core.views](core.views.md) | 28 |
| `attempt(limits)` | Count an attempt before checking it, so parallel guesses cannot slip through. | [accounts.views](accounts.views.md), [core.views](core.views.md) | 33 |
| `clear_after_success(limits)` | Forget the attempts for this account. The shared per-address counter only takes back this one attempt, so one valid account cannot be used to reset it. | [accounts.views](accounts.views.md), [core.views](core.views.md) | 58 |
| `purge()` |  | [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md) | 73 |

Only used inside: `_key`.


## Connections

- **Uses:** [accounts.models](accounts.models.md)
- **Used by:** [accounts.views](accounts.views.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [core.views](core.views.md)
