---
kind: project
tags: [project]
---

# Known issues

As of 25 December 2026, on `main` at 1.6.1.

What was solved is in [History](../history/History.md).

**On GitHub**
- **The `security` job is red** because of the official `postgres:17-trixie` and `caddy:2-alpine` images. Our own image is clean. Only new official images fix it.
- `PREVIOUS` in `checks.yml` is still `v1.3.0`, while the rule is to set it to the last release.

**Found while writing the manual**, all described in [Behaviour that may surprise you](../../wiki/problems/surprises.md)
- A `.zip` inventory backup that is damaged inside its compressed data raises `zlib.error` in [core.archives](../code/core.archives.md), `read_inventory`. The browser shows “Something went wrong” and the command line a traceback, instead of “This is not an inventory backup, or it is damaged.” Nothing is changed.
- A category that an import creates is only counted, also when its rows have serial numbers.
- An import with quantity 1 for a piece that somebody has says “is one piece, so there can only be 1”, and doesn't mention the person.
- After “Check the file”, an import needs the file to be chosen again. It also says “1 rows”.
- Long passwords that repeat a common one, such as `passwordpassword`, are accepted.
- Locations have three levels. A room, cabinet, shelf and box is four, so two have to be combined.

- A room with the name `items`, in small letters, breaks the catalogue, which says “Something went wrong”. The page Locations doesn't have this mistake any more. An attribute with that name probably breaks the catalogue too. It is the same mistake as in [the audit log](../history/2026-12-25%20A%20deleted%20group%20broke%20the%20audit%20log.md): `rooms.items` in a template finds the key before the method.

**Settings of models and templates**
- Those that people can notice are also in [Behaviour that may surprise you](../../wiki/problems/surprises.md).
- `item add` on the command line finds a model only with the same brand and unit. Without them it says that the model “has no versions”, although it means another, new one.
- The import still calls its box “create missing” in the messages, while the box now says “Create what is missing, such as categories, locations and versions”.
- Two records that become the same kind, condition and batch stay two records. They are counted together, and each keeps its label.
- Nobody can see beforehand that typing `12m` for an attribute that was a number makes it a text for all items.
- The page “Edit” of an item shows at most 60 lines, and the catalogue 12 for each item. The rest is on their own pages.
- The picture of “My items” in the manual still has the page from before personal things stayed with their owner.
- Some pictures of the manual show the pages from before “Add item” was made simpler: the catalogue, the settings and the versions of the filament. The pictures of the packs and the template form are also from before the page “Categories and templates”.
- A typed list under Packs can't be edited, only added to. To take a line out, remove the pack and type it again.
- There is no page to tidy the shared list of attributes and their choices.
- A number to warn at on a version does nothing while the alert of the model counts everything together, and the page doesn't say so.
- A date attribute that makes versions gives no warning.
- Without JavaScript, adding a row in the settings loses a chosen picture, and deleting a template doesn't ask first.
- `docker compose up` by hand updates the database without a backup before it. `scripts/update.sh` does make one.

**Waiting for others**
- Pillow CVE-2026-137940 has no fix yet. It can't be reached from this application. The reason is in `scripts/security-check.sh`.

**Not tried yet**
- Real phones and Safari, real printers, and a real mail server with STARTTLS and a password.

**Limits**
- The interface is in English. Arabic text works everywhere, but the menus aren't translated.
