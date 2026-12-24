---
kind: system
tags: [system]
---

# Configuration

There are three places, and a value is in only one of them.

| Where | What | Who changes it |
| --- | --- | --- |
| `.env` | What differs for each server | Whoever runs the server |
| `secrets/` | Four random secrets, and the mail password | `scripts/setup.sh` makes them |
| Settings in the browser | Name, logo, [address](Address%20and%20host%20names.md), look, idle time, backups: [Table SiteSettings](../code/Table%20SiteSettings.md) | An administrator |

| In `.env` | Meaning |
| --- | --- |
| `SITE_HOST` | The first address. Always keeps working |
| `BIND_ADDRESS`, `HTTPS_PORT`, `HTTP_PORT` | Where the proxy listens |
| `ALLOWED_NETWORKS` | Who gets an answer |
| `TLS_MODE` | `internal`: Caddy's own certificates. `files`: yours, in `certs/` |
| `TIME_ZONE`, `BACKUP_PATH` | For the daily [Backups](Backups.md) |
| `MAIL_…` | [Email](../topics/Email.md) |
| `MAX_UPLOAD_MB`, `SESSION_ABSOLUTE_HOURS`, `WEB_WORKERS`, `HSTS_SECONDS` | Limits |

- A missing secret stops the application at the start, instead of using a known value: [config.env](../code/config.env.md).
- `setup.sh` can be run again. It never overwrites anything.
- `.env`, `secrets/`, `certs/` and backups are ignored by git. Keep it that way.
