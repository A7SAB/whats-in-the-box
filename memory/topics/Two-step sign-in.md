---
kind: topic
tags: [topic/people]
---

# Two-step sign-in

Codes from an authenticator app, without any outside service. Code: [accounts.twofactor](../code/accounts.twofactor.md).

- Each code works once; the last used step is remembered.
- The secret is encrypted with `FIELD_ENCRYPTION_KEY`. Without that key everybody sets it up again; nothing else is lost.
- Ten recovery codes, of which only a digest is kept, made with `DJANGO_SECRET_KEY`. Changing that key ends the unused codes.
- It can be required for everybody with administrative access.
- The clock of the server must be right.

See [Signing in](Signing%20in.md), [Configuration](../system/Configuration.md), [Partial backups and restores](../system/Partial%20backups%20and%20restores.md).
