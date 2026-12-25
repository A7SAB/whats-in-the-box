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

## The website

`website/build.py` makes a website from the same pages, and `.github/workflows/website.yml` puts it on GitHub Pages after every change on `main`. On a pull request it is only built, as a check.

- **Never change the text in `website`.** The script changes only a copy: the menu comes from the lists in `wiki/README.md`, pictures come along, and links to files outside `wiki` go to GitHub. A page that isn't in those lists stops the build.
- To look at it: `pip install --require-hashes -r website/requirements.txt`, `python website/build.py`, then `python -m http.server -d website/build/site`.
- The tool is Zensical, by the makers of Material for MkDocs, which only gets fixes since the end of 2025. It is still a beta, so its version is fixed. For a newer one, change `website/requirements.in`, run `pip-compile --generate-hashes --strip-extras requirements.in` in that folder, and look at the pages. The wiki is plain Markdown, so another tool can take its place.
- It loads nothing from other servers: the font comes from `src/static`, and diagrams are pictures. Mermaid would need a script from elsewhere.
- GitHub Pages has to be on, once: the settings of the repository, Pages, Source, GitHub Actions.

When something on the screen changes, search `wiki` for the old word. The table of permissions in `wiki/administration/users-and-roles.md` follows [accounts.capabilities](../code/accounts.capabilities.md), and the version is at the top of `wiki/README.md`. `python memory/refresh.py --check` finds links that lead nowhere, but not text that is out of date.

Showing it inside the application is an [idea that was not built](../project/Ideas%20that%20were%20not%20built.md) yet.
