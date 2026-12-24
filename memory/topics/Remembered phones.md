---
kind: topic
tags: [topic/people]
---

# Remembered phones

“Keep me signed in” makes a [Table Device](../code/Table%20Device.md), so that scanning a shelf doesn't ask for a password. Code: [accounts.devices](../code/accounts.devices.md).

- Such a session is limited to `REMEMBERED` in [accounts.capabilities](../code/accounts.capabilities.md): put, take, check, change quantities, add items, print labels, see holders.
- Anything else raises `PasswordNeeded`, and the page asks for the password first.
- The token in the cookie changes at each use, and only its hash is kept. If an old one comes back, somebody copied it: the device is removed and it is logged. Two pages that open together get 60 seconds of grace.
- 30 days by default; 0 in Settings turns it off for everybody. At most 10 for each person.

See [Signing in](Signing%20in.md), [Services and the Actor](../system/Services%20and%20the%20Actor.md).
