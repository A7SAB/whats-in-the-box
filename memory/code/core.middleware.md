---
generated: true
kind: module
app: core
tags: [code/module]
---

# core.middleware

No description in the file. 7 functions and classes.

File: `src/core/middleware.py`, 130 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class ClosedMiddleware` | While a full backup is restored, there may be no tables to ask, and new entries would be lost. |  | 28 |
| `class HostMiddleware` | Only answer to our own names. Anyone who arrives by another one, or without HTTPS, is sent on. |  | 45 |
| `class SecurityHeadersMiddleware` | Strict content security policy: no inline script, no inline style, no third parties. |  | 64 |
| `client_ip(request)` | The address the reverse proxy saw. |  | 81 |
| `class ClientAddressMiddleware` |  |  | 103 |
| `class ActorMiddleware` |  |  | 115 |

Only used inside: `_valid_ip`.


## Connections

- **Uses:** [core.actor](core.actor.md), [core.address](core.address.md), [core.backups](core.backups.md)
