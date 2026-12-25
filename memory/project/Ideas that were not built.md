---
kind: project
tags: [project]
---

# Ideas that were not built

- **A camera scanner inside the page.** Now the camera of the phone opens the link. The `Permissions-Policy` header in [core.middleware](../code/core.middleware.md) turns the camera off, so that has to change too.
- **The wiki inside the application.** For now it is only in the repository and on a website, as asked for by the owner. The idea: serve the pages of `wiki` at `/help/`, readable without an account, with a search and links from the pages people get stuck on. The image has no `docs` or `wiki` folder yet, and the pages use pictures from `docs/images`.
- **Kits:** a fixed set of things that is taken together.
- **A reminder by email** for things that are overdue, run low or expire. The [mailer](../topics/Email.md) exists, but only for reports.
- **History for ordinary users.** Now it is in the [Audit log](../topics/Audit%20log.md), with its own permission, and [names](../decisions/Names%20of%20holders%20are%20private.md) are the difficulty.
- **An Arabic interface.** The fonts and PDFs can do it; the texts and the layout from right to left can't yet.
- **Packs from the internet.** [inventory.packs](../code/inventory.packs.md) is ready for it, but [the web container can't fetch them](../decisions/The%20web%20container%20has%20no%20way%20out.md).
