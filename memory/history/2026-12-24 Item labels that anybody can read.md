---
kind: history
date: 2026-12-24
type: change
version: 1.6.1
summary: Anyone who scans the label of an item sees what it is, without signing in.
tags: [history]
---

# Item labels that anybody can read

**Why:** a person who finds a thing should be able to see what it is and where it belongs. Shelf labels could already do that.

**What was done:** item labels have a secret part, like shelf labels. They open a page to read, without names of people, serial number or notes. Doing anything still needs an account.

**Watch out:** labels printed before 1.6.1 don't have the secret part. They keep working, but ask for a sign-in first.

**See:** [QR labels and scanning](../topics/QR%20labels%20and%20scanning.md), [Scanning needs no account](../decisions/Scanning%20needs%20no%20account.md), [Names of holders are private](../decisions/Names%20of%20holders%20are%20private.md), [tests.test_labels_in_public](../code/tests.test_labels_in_public.md)
