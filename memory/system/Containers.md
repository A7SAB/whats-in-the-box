---
kind: system
tags: [system]
---

# Containers

```mermaid
flowchart LR
  U[Browser or phone] -- HTTPS --> P[proxy: Caddy]
  P --> W[web: Django, Gunicorn]
  W --> D[(db: PostgreSQL 17)]
  S[scheduler] --> D
  M[mailer] --> D
  M --> Mail[Your mail server]
  S -- writes --> B[(Backups)]
  W -. reads only .-> B
```

| Container | Job |
| --- | --- |
| proxy | HTTPS and the network filter. The only one with open ports |
| web | The pages. Two workers with four threads |
| scheduler | [Backups](Backups.md), restores, tidying up, and the [Command line](Command%20line.md) |
| migrate | Brings the database up to date at the start, then stops |
| mailer | [Email](../topics/Email.md). Runs only when a mail server is set |
| db | The database |

- The networks `app` and `data` have no route to the internet. See [The web container has no way out](../decisions/The%20web%20container%20has%20no%20way%20out.md).
- web, scheduler, migrate and mailer are the same image with another command.
- They are read-only, run as user 10001 and have no pip in them.
- db and proxy are images of our own as well, from `docker/db` and `docker/proxy`: [Our own database and proxy images](../decisions/Our%20own%20database%20and%20proxy%20images.md). The proxy has no shell, so `docker compose exec proxy sh` doesn't work.
- The database user of the application isn't a superuser.

Files: `docker-compose.yml`, `Dockerfile`, `docker/db`, `docker/proxy`, `docker/Caddyfile`, `docker/db-init/10-app-role.sh`. See [Configuration](Configuration.md), [The old name stays inside](../decisions/The%20old%20name%20stays%20inside.md).
