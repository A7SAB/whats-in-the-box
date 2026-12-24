---
generated: true
kind: module
app: accounts
tags: [code/module]
---

# accounts.middleware

Session lifetime, remembered devices, forced password changes and mandatory two-step sign-in.

File: `src/accounts/middleware.py`, 86 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class DeviceMiddleware` | Ends stale sessions, and quietly starts a limited one on a remembered device. |  | 17 |
| `class AccountPolicyMiddleware` | Temporary passwords must be replaced, and two-step sign-in set up where required. |  | 69 |


## Connections

- **Uses:** [accounts.devices](accounts.devices.md), [audit.log](audit.log.md), [core.actor](core.actor.md), [core.models](core.models.md)
