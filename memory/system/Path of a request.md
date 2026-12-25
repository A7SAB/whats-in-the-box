---
kind: system
tags: [system]
---

# Path of a request

The order is in [config.settings](../code/config.settings.md), and it matters.

1. Caddy: is this network allowed? Then HTTPS.
2. `ClosedMiddleware`: is a full backup being restored? Then only a notice, because there may be no tables to ask. See [Backups](Backups.md).
3. `HostMiddleware`: one of [our names](Address%20and%20host%20names.md)? Before the rest, so nothing else sees a request for an unknown one.
4. Security headers: [Nothing inline in the pages](../decisions/Nothing%20inline%20in%20the%20pages.md).
5. Session and account.
6. `ClientAddressMiddleware`: the address of the visitor. Only the last `X-Forwarded-For` counts, because our own proxy wrote that one.
7. `DeviceMiddleware`: is the session too old? Is this one of the [Remembered phones](../topics/Remembered%20phones.md)?
8. `LoginRequiredMiddleware`: every page needs a sign-in, unless it says otherwise.
9. `ActorMiddleware`: makes `request.actor`. See [Services and the Actor](Services%20and%20the%20Actor.md).
10. `AccountPolicyMiddleware`: a temporary password, or two-step sign-in that is required.
11. The view, from the list of [Addresses](../code/Addresses.md).

Code: [core.middleware](../code/core.middleware.md), [accounts.middleware](../code/accounts.middleware.md).
