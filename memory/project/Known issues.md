---
kind: project
tags: [project]
---

# Known issues

As of 24 December 2026, on `main` at 1.6.1.

What was solved is in [History](../history/History.md).

**On GitHub**
- **The release tags are missing** in this repository. So the `update` job fails (“pathspec 'v1.3.0' did not match”), and `git checkout v1.3.0`, as the [Proxmox guide](../../docs/proxmox.md) says, doesn't work either. Fix: push the tags. See [Checks on GitHub](../how-to/Checks%20on%20GitHub.md), [Make a release](../how-to/Make%20a%20release.md).
- **The `security` job is red** because of the official `postgres:17-trixie` and `caddy:2-alpine` images. Our own image is clean. Only new official images fix it.
- `PREVIOUS` in `checks.yml` is still `v1.3.0`, while the rule is to set it to the last release.

**Waiting for others**
- Pillow CVE-2026-137940 has no fix yet. It can't be reached from this application. The reason is in `scripts/security-check.sh`.

**Not tried yet**
- Real phones and Safari, real printers, and a real mail server with STARTTLS and a password.

**Limits**
- The interface is in English. Arabic text works everywhere, but the menus aren't translated.
