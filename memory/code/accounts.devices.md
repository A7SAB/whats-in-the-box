---
generated: true
kind: module
app: accounts
tags: [code/module]
---

# accounts.devices

Staying signed in on a phone, so that scanning a box doesn't mean typing a password.

A remembered device gives a session limited to capabilities.REMEMBERED (search,
put, take, check). Anything beyond that asks for the password again; see
core.actor.Actor.require.

File: `src/accounts/devices.py`, 101 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `describe(agent)` | A short name such as “iPhone, Safari”, for the list of devices. |  | 33 |
| `set_cookie(response, device, token)` |  | [accounts.middleware](accounts.middleware.md), [accounts.views](accounts.views.md) | 44 |
| `remember(request, user)` | Create a device for someone who just proved who they are. Returns (device, token) or None. | [accounts.views](accounts.views.md) | 49 |
| `recognise(request)` | Return (user, device, new token) for a valid device cookie, else None. | [accounts.middleware](accounts.middleware.md) | 73 |
| `forget(request)` |  | [accounts.views](accounts.views.md) | 98 |

Only used inside: `_hash`, `_lookup`.


## Connections

- **Uses:** [accounts.models](accounts.models.md), [audit.log](audit.log.md), [core.actor](core.actor.md), [core.models](core.models.md)
- **Used by:** [accounts.middleware](accounts.middleware.md), [accounts.views](accounts.views.md)
