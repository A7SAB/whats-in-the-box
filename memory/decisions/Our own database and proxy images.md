---
kind: decision
tags: [decision]
---

# Our own database and proxy images

**Decision:** `db` and `proxy` are built here, from `docker/db` and `docker/proxy`, and no longer the official images as they are.

**Why:** the security check was red for weeks because of parts that we don't use or that were made with an old version of Go. Only their makers could fix that. A check that is always red hides the next real problem. Leaving those findings out of the check would hide them too.

**How:**
- **db** is the official `postgres:17-trixie` without `gosu`, which a script of a few lines with Debian's `setpriv` replaces, and without the example certificate. PostgreSQL and the form of the data are the same.
- **proxy** is Caddy with its usual modules, made from its source, in an image with nothing else in it. `go.mod` and `go.sum` fix every version. `scripts/lock-deps.sh` renews them.

**Cost:** the server builds Caddy, with about 1 GB of memory, 2 minutes on 2 cores, and 2 GB for the build cache. It happens only when Caddy or Go has a new version.

**Considered:** the Alpine image of PostgreSQL. It sorts text in another way, which can break the indexes of a database that is there already. Ready images from a registry: then a server runs what somebody else built.

**Watch:** a scan still finds a program that a later step writes over. Remove it, and put the new one in another folder.

See [Containers](../system/Containers.md), [Checks on GitHub](../how-to/Checks%20on%20GitHub.md), [No outside services](No%20outside%20services.md).
