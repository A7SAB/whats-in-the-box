---
generated: true
kind: test
app: tests
tags: [code/test]
---

# tests.test_auth

No description in the file. 5 functions and classes.

File: `src/tests/test_auth.py`, 293 lines.

## PasswordStorage



- argon2id is the default

## SignIn



- username or email any case
- same answer for unknown wrong and deactivated
- sixth try is blocked even with the right password
- spraying many accounts from one address is blocked
- a success does not reset the address counter
- forged forwarding header does not change the address
- unknown usernames are not logged
- next only accepts this site
- session key changes at sign in
- deactivating ends the session at once
- idle and absolute limits
- temporary password must be changed
- weak passwords are refused

## TwoStep



- password alone is not enough
- code works once
- recovery code works once
- code guessing is limited across sign ins
- secret is encrypted
- can be required for administrators

## RememberedDevice



- cookie is locked down and stored hashed
- not ticking the box leaves no device
- scanning later needs no password
- stale session is replaced and open form still works
- everything sensitive asks for the password
- typing the password unlocks
- confirming is rate limited
- token rotates and a copied cookie ends the device
- two pages opened together both work
- what ends it
- removing a lost phone ends its session
- others cannot remove my device

## Transport



- plain http is redirected but health is not

## Connections

- **Uses:** [accounts.models](accounts.models.md), [accounts.services](accounts.services.md), [accounts.twofactor](accounts.twofactor.md), [audit.models](audit.models.md), [core.models](core.models.md), [tests.helpers](tests.helpers.md)
