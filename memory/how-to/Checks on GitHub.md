---
kind: how-to
tags: [how-to]
---

# Checks on GitHub

`.github/workflows/checks.yml` runs on every push and every Monday.

| Job | What it does |
| --- | --- |
| `test` | All [Tests](Tests.md) on PostgreSQL 17, and whether a migration is missing |
| `security` | `scripts/security-check.sh`: ruff, bandit, pip-audit, and Trivy on three images |
| `update` | Installs an earlier release with the real compose file, updates it, and goes back |

- `security` can be red while the tests pass: it also scans the official PostgreSQL and Caddy images, and only new official images fix those. It stays strict on purpose.
- An exception goes into `security-check.sh`, with its reason. Remove it when there is a fix.
- `update` needs the tag of the earlier release, in `PREVIOUS`.

How it stands now: [Known issues](../project/Known%20issues.md).
