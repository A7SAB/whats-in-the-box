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
- Archiving or deleting a room or cabinet looks only at what lies in it directly. Its boxes stay active, with the old name.
- A category that an import creates is only counted, also when its rows have serial numbers.
- An import with quantity 1 for a piece that somebody has says “is one piece, so there can only be 1”, and doesn't mention the person.
- After “Check the file”, an import needs the file to be chosen again. It also says “1 rows”.
- Long passwords that repeat a common one, such as `passwordpassword`, are accepted.
- Locations have three levels. A room, cabinet, shelf and box is four, so two have to be combined.

**Waiting for others**
- Pillow CVE-2026-137940 has no fix yet. It can't be reached from this application. The reason is in `scripts/security-check.sh`.

**Not tried yet**
- Real phones and Safari, real printers, and a real mail server with STARTTLS and a password.

**Limits**
- The interface is in English. Arabic text works everywhere, but the menus aren't translated.
