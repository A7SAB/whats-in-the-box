---
kind: how-to
tags: [how-to]
---

# How to keep the wiki

The [wiki](../../wiki/README.md) is the guide for the people who use the application or look after it. These notes are for whoever works on it. Don't mix them: the wiki has no names of functions, and these notes don't explain which button to select.

- **One copy.** The user guide and the administrator guide were moved into it. What is needed when the site is down, such as [installing](../../README.md) and [recovery](../../docs/backup-and-recovery.md), stays in `docs`. The wiki links to it and doesn't repeat it.
- **One question for each page.** A new page also goes into the list in `wiki/README.md`.
- **Say who can do it** when a page needs a permission, with the words of [Capabilities](../code/Capabilities.md).
- **Use the words on the screen**, in bold: **Put back**. Look them up in the templates, because people search the page for that word. The terms are in [Words](../../wiki/words.md).
- Plain Markdown, with links relative to the file, so that it can be read on GitHub, in an editor, and later in the application.
- Made-up names and `example.com` only.

When something on the screen changes, search `wiki` for the old word. The table of permissions in `wiki/administration/users-and-roles.md` follows [accounts.capabilities](../code/accounts.capabilities.md), and the version is at the top of `wiki/README.md`. `python memory/refresh.py --check` finds links that lead nowhere, but not text that is out of date.

Showing it inside the application is an [idea that was not built](../project/Ideas%20that%20were%20not%20built.md) yet.
