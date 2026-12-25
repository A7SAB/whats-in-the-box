---
kind: how-to
tags: [how-to]
---

# How to keep the wiki

The [wiki](../../wiki/README.md) is the manual: the primary documentation of the whole application, for people who use it, look after it, run the server, or want to know how it is built. These notes are for whoever works on the code. Outside the reference pages, the wiki has no names of functions, and these notes don't explain which button to select.

- **One copy.** The guides that were in `docs` are part of it, and the files there only point to it. The README keeps the short installation, and leads visitors to [the website](https://a7sab.github.io/whats-in-the-box/). If a page moves, correct its address there too, because `refresh.py --check` doesn't look at web addresses.
- **Four kinds of pages,** after Diátaxis: tutorials in `start`, explanations in `concepts`, steps for a task in `everyday`, `inventory`, `administration` and `server`, facts in `reference`, and `problems`. Don't mix them on a page. A new page also goes into the list in `wiki/README.md`.
- **Write for somebody who has never seen the application.** Explain a term where it is first used. A link adds to an explanation and never replaces it. Short sentences, “you”, no idioms, no “simply” or “just”. The models are the style guides of Google and Microsoft.
- **Say what happens when it doesn't work.** What somebody tries, why it can't be done, the exact message, what changed in the records, and what to do. Copy the message from the running application, and never make one up. A gap goes in `wiki/problems/surprises.md` and in [Known issues](../project/Known%20issues.md).
- **The same example everywhere.** An equipment room with Cabinet A and B and boxes A-01 to B-03, Sara, Omar, Lina, Tom and Maya, two FortiGate firewalls, 35 cables, ten spools of PLA filament in four colors, cable ties that nobody counts, and three crimping tools. The table of people is in `wiki/README.md`.
- **Three notices:** `> [!NOTE]` can be skipped, `> [!WARNING]` is easy to get wrong, `> [!CAUTION]` can lose data or lock people out. Not two in a row, and not inside a list.
- **Say who can do it** when a page needs a permission, with the words of [Capabilities](../code/Capabilities.md).
- **Use the words on the screen**, in bold: **Put back**. Look them up in the templates, because people search the page for that word. The terms are in [Words](../../wiki/words.md).
- **Diagrams** are Mermaid, in the text. Keep them small, and from top to bottom, because phones are narrow. `box` is a reserved word in sequence diagrams.
- **Pictures** with numbers are `docs/images/manual-*.png`. They show the example above, and the numbers are explained beside them. What stands under a list item, such as a block of code, is indented by four spaces, or the website starts counting again.
- Plain Markdown, with links relative to the file, so that it can be read on GitHub, in an editor, and later in the application.
- Made-up names and `example.com` only.

## The website

`website/build.py` makes a website from the same pages, and `.github/workflows/website.yml` puts it on GitHub Pages after every change on `main`. On a pull request it is only built, as a check.

- **Never change the text in `website`.** The script changes only a copy: the menu comes from the lists in `wiki/README.md`, pictures come along, notices get the look of the website, and links to files outside `wiki` go to GitHub. A page that isn't in those lists stops the build.
- To look at it: `pip install --require-hashes -r website/requirements.txt`, `python website/build.py`, then `python -m http.server -d website/build/site`.
- The tool is Zensical, by the makers of Material for MkDocs, which only gets fixes since the end of 2025. It is still a beta, so its version is fixed. For a newer one, change `website/requirements.in`, run `pip-compile --generate-hashes --strip-extras requirements.in` in that folder, and look at the pages. The wiki is plain Markdown, so another tool can take its place.
- It loads nothing from other servers: the font comes from `src/static`. The theme would load Mermaid from another server, so the build downloads it, checks its checksum, and puts it on the site, only for pages with a diagram. Use the main version that the theme asks for, which is in its `bundle` script.
- GitHub Pages has to be on, once: the settings of the repository, Pages, Source, GitHub Actions.

When something on the screen changes, search `wiki` for the old word. The table of permissions in `wiki/reference/permissions.md` follows [accounts.capabilities](../code/accounts.capabilities.md), and the version is at the top of `wiki/README.md`. `python memory/refresh.py --check` finds links that lead nowhere, but not text that is out of date.

Showing it inside the application is an [idea that was not built](../project/Ideas%20that%20were%20not%20built.md) yet.
