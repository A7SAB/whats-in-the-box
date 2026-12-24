---
generated: true
kind: module
app: accounts
tags: [code/module]
---

# accounts.twofactor

TOTP two-step sign-in, working entirely offline.

File: `src/accounts/twofactor.py`, 107 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `encrypt(value)` |  | [core.archives](core.archives.md), [core.views](core.views.md) | 28 |
| `decrypt(value)` |  | [core.archives](core.archives.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md) | 32 |
| `new_secret()` |  | [accounts.views](accounts.views.md) | 36 |
| `qr_svg(user, secret, issuer)` |  | [accounts.views](accounts.views.md) | 40 |
| `enable(actor, user, secret, code)` | Turn on two-step sign-in if the code proves the app is set up. Returns recovery codes. | [accounts.views](accounts.views.md) | 63 |
| `disable(actor, user, action='2fa.disabled')` |  | [accounts.services](accounts.services.md), [accounts.views](accounts.views.md) | 83 |
| `verify(actor, user, code)` | Check a TOTP or recovery code. Each one works once. | [accounts.views](accounts.views.md) | 91 |

Only used inside: `_cipher`, `_matching_step`, `_digest`, `_replace_recovery_codes`.


## Connections

- **Uses:** [accounts.models](accounts.models.md), [audit.log](audit.log.md)
- **Used by:** [accounts.services](accounts.services.md), [accounts.views](accounts.views.md), [core.archives](core.archives.md), [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md), [core.views](core.views.md)
- **Tests that touch it:** [tests.test_archives](tests.test_archives.md), [tests.test_auth](tests.test_auth.md), [tests.test_system](tests.test_system.md)
