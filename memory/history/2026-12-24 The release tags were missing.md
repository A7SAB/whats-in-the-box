---
kind: history
date: 2026-12-24
type: fix
version: 1.6.1
summary: The repository has release tags, so going back to an earlier version and the update check work.
tags: [history]
---

# The release tags were missing

**What was wrong:** the `update` job on GitHub failed with “pathspec 'v1.3.0' did not match”. `git checkout v1.3.0`, as the Proxmox guide says, didn't work either.

**Why:** the code was copied to this repository without its tags.

**What was done:** the tags `v1.1.1`, `v1.2.0`, `v1.3.0` and `v1.6.1` were pushed. The `update` job passes since then. There are no tags for 1.4.0, 1.5.0 and 1.6.0.

**Watch out:** `git push` doesn't send tags. Push the tag of each release by its name, such as `git push origin v1.6.1`.

**See:** [Make a release](../how-to/Make%20a%20release.md), [Checks on GitHub](../how-to/Checks%20on%20GitHub.md), [the Proxmox guide](../../docs/proxmox.md)
