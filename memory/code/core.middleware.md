---
generated: true
kind: module
app: core
tags: [code/module]
---

# core.middleware

No description in the file. 6 functions and classes.

File: `src/core/middleware.py`, 113 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class HostMiddleware` | Only answer to our own names. Anyone who arrives by another one, or without HTTPS, is sent on. |  | 28 |
| `class SecurityHeadersMiddleware` | Strict content security policy: no inline script, no inline style, no third parties. |  | 47 |
| `client_ip(request)` | The address the reverse proxy saw. |  | 64 |
| `class ClientAddressMiddleware` |  |  | 86 |
| `class ActorMiddleware` |  |  | 98 |

Only used inside: `_valid_ip`.


## Connections

- **Uses:** [core.actor](core.actor.md), [core.address](core.address.md)
