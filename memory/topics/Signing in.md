---
kind: topic
tags: [topic/people]
---

# Signing in

- With a username or an email address, in any case. Passwords are kept with Argon2id, at least 12 characters.
- An unknown name, a wrong password and a deactivated account get the same answer, in the same time.
- **Guessing is limited** in the database, so all workers share the counters: 5 tries for one account from one address, 25 for an address, 25 for an account, then 15 minutes of waiting. A success doesn't reset the count of the address. Code: [accounts.throttle](../code/accounts.throttle.md).
- A session ends after 30 idle minutes (a setting) or 12 hours (`SESSION_ABSOLUTE_HOURS`).
- Deactivating somebody ends their sessions at once.
- A new account must choose its own password first.
- There is no self-registration and [no default administrator](../decisions/No%20default%20administrator.md).

Also: [Two-step sign-in](Two-step%20sign-in.md), [Remembered phones](Remembered%20phones.md). Code: [accounts.views](../code/accounts.views.md), [accounts.backends](../code/accounts.backends.md), [accounts.middleware](../code/accounts.middleware.md). Tests: [tests.test_auth](../code/tests.test_auth.md).
