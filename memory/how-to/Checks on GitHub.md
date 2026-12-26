---
kind: how-to
tags: [how-to]
---

# Checks on GitHub

`.github/workflows/checks.yml` runs on every push and every Monday.

| Job | What it does |
| --- | --- |
| `memory` | `python memory/refresh.py --check`: whether the notes on the code and the list of the history are up to date, and every link in the notes and the wiki works |
| `test` | All [Tests](Tests.md) on PostgreSQL 17, and whether a migration is missing |
| `website` | In its own file, `website.yml`: builds [the website of the wiki](How%20to%20keep%20the%20wiki.md), and publishes it from `main` |
| `security` | `scripts/security-check.sh`: ruff, bandit, pip-audit, and Trivy on three images |
| `update` | Installs an earlier release with the real compose file, updates it, and goes back |

- `security` can turn red without a change here, when a new problem becomes known. For the proxy, run `scripts/lock-deps.sh` and commit `docker/proxy`. For the database, a new official image is needed, or what is wrong can be left out: see [Our own database and proxy images](../decisions/Our%20own%20database%20and%20proxy%20images.md). It stays strict on purpose.
- `update` binds to 127.0.0.1, because GitHub's machine sometimes has a program of its own on port 443 of another local address.
- An exception goes into `security-check.sh`, with its reason. Remove it when there is a fix.
- `update` needs the tag of the earlier release, in `PREVIOUS`.

How it stands now: [Known issues](../project/Known%20issues.md).
