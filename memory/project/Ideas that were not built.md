---
kind: project
tags: [project]
---

# Ideas that were not built

- **A camera scanner inside the page.** Now the camera of the phone opens the link. The `Permissions-Policy` header in [core.middleware](../code/core.middleware.md) turns the camera off, so that has to change too.
- **A reminder by email** for things that are overdue. The [mailer](../topics/Email.md) exists, but only for reports.
- **History for ordinary users.** Now it is in the [Audit log](../topics/Audit%20log.md), with its own permission, and [names](../decisions/Names%20of%20holders%20are%20private.md) are the difficulty.
- **An Arabic interface.** The fonts and PDFs can do it; the texts and the layout from right to left can't yet.
- **Packs from the internet.** [inventory.packs](../code/inventory.packs.md) is ready for it, but [the web container can't fetch them](../decisions/The%20web%20container%20has%20no%20way%20out.md).
