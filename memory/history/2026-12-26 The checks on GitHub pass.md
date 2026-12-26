---
kind: history
date: 2026-12-26
type: fix
version: next
summary: The security check passes, because the database and web server images are built here without the old parts, and the update check no longer trips over a taken port.
tags: [history]
---

# The checks on GitHub pass

**What was wrong:** every pull request showed a failed check. `security` was always red, and `update` now and then.

**Why:**
- The official PostgreSQL image has `gosu`, made with an old version of Go, and an example certificate key. The official Caddy image was seven weeks old, with old Alpine packages, Go and libraries.
- GitHub's machine sometimes has a program of its own on port 443 of 127.0.0.2. Our proxy asked for port 443 on every address, and couldn't start.

**What was done:** both images are built here, without those parts. No finding is ignored for it. The `update` check listens only on 127.0.0.1.

**Watch out:** a newly found problem can turn `security` red again without a change here. [Checks on GitHub](../how-to/Checks%20on%20GitHub.md) says what to do then.

**See:** [Our own database and proxy images](../decisions/Our%20own%20database%20and%20proxy%20images.md), [Containers](../system/Containers.md)
