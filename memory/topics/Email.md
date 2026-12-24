---
kind: topic
tags: [topic/output]
---

# Email

Only for sending reports, and off unless `MAIL_HOST` is set.

The web container puts the email in [Table OutgoingEmail](../code/Table%20OutgoingEmail.md). The `mailer` container, the only one with a way out, delivers it: [documents.management.commands.run_mailer](../code/documents.management.commands.run_mailer.md).

- It tries again after 1, 5, 15, 60 and 240 minutes. A wrong password or a refused address isn't tried again.
- Only your own reports, to at most 10 addresses, 20 emails an hour. Settings can limit the domains.
- Every one is in the [Audit log](Audit%20log.md) with its recipients.

Why: [The web container has no way out](../decisions/The%20web%20container%20has%20no%20way%20out.md).
