---
kind: topic
tags: [topic/inventory]
---

# QR labels and scanning

| Address | Opens |
| --- | --- |
| `/b/14-XXXXXXXXXX` | A place. Without signing in: names and quantities |
| `/i/12-XXXXXXXXXX` | A thing. Without signing in: what it is, whether it is in use, where it belongs |
| `/b/14`, `/i/12` | The same, but asks for a sign-in |

The addresses are short on purpose: fewer characters make bigger squares in the code.

- The part after the dash is random, about 50 bits, and only on the label. So nobody can look through the shelves by trying numbers. See [Scanning needs no account](../decisions/Scanning%20needs%20no%20account.md).
- Without an account you never see people, owners, serial numbers or notes. Personal things aren't listed at all.
- After signing in, a place offers **Put**, **Take** and **Check**. [Table Location](../code/Table%20Location.md) remembers who checked last.
- **Put** a piece here, and it leaves wherever it was, also a loan. Putting in what you took yourself closes your loan first, so it isn't counted twice. That was a bug until 1.6.0.
- **Something unknown** goes in with only a name and a photo, in the group and category for unsorted things (`unsorted()`), until somebody sorts it.
- Something with only a label shows its labels as buttons instead of a number. What can't be taken because of its condition says why.
- **Undo** works for ten minutes. What to undo is kept in the session on the server.
- **Check** compares with what was on the screen. If somebody changed it meanwhile, it asks to count again.
- `#14` in the search box opens place 14, for when a label won't scan.

Labels printed before 1.3 (places) and 1.6.1 (things) have no code. They work after signing in.

Code: [inventory.scan](../code/inventory.scan.md), [documents.services](../code/documents.services.md). Tests: [tests.test_labels_in_public](../code/tests.test_labels_in_public.md), [tests.test_inventory](../code/tests.test_inventory.md).
