# Configuration file

[Wiki](../README.md) › Reference

A few settings are needed before the application starts, so they can't be in the browser. They are in the file `.env` in the folder of the application. `./scripts/setup.sh` makes this file. Everything else is under [Settings](../administration/settings.md).

**To change something:** edit the file, and run `docker compose up -d`. A `docker compose restart` isn't enough, because it doesn't read the file again. Then [save the server's own files](../server/maintenance.md#save-the-servers-own-files).

## Address and network

| Line | Default | Meaning |
| --- | --- | --- |
| `SITE_HOST` | `inventory.lan` | The name or IP address for the first visit, without `https://`. It always keeps working, whatever is under Settings. So it is your way back if a new address doesn't work |
| `BIND_ADDRESS` | `0.0.0.0` | The address of this server on which it listens. `0.0.0.0` means every network that it is in |
| `HTTPS_PORT` | `443` | The port for the site. If you change it to `8443`, people type `https://inventory.example.com:8443`, and the labels contain the port too |
| `HTTP_PORT` | `80` | Only sends people on to HTTPS |
| `ALLOWED_NETWORKS` | `private_ranges` | Who gets an answer, with spaces between the networks. `private_ranges` stands for the internal ranges 10.x, 172.16 to 172.31, and 192.168.x. Add `100.64.0.0/10` for Tailscale. See [Limit who can connect](../server/security.md#limit-who-can-connect) |
| `TLS_MODE` | `internal` | `internal`: the server makes its own certificate. `files`: it uses `certs/site.crt` and `certs/site.key`. See [Get rid of the certificate warning](../server/address-and-certificate.md#get-rid-of-the-certificate-warning) |
| `HSTS_SECONDS` | `31536000` (a year) | For how long a browser insists on HTTPS after a visit. Use `0` while you are testing |

## Time and storage

| Line | Default | Meaning |
| --- | --- | --- |
| `TIME_ZONE` | `UTC` | The time zone for all times on the screen and for the hour of the backup, such as `Europe/Berlin` |
| `BACKUP_PATH` | `./backups` | The folder for backups. Use another disk. User 10001 must be allowed to write there |
| `MAX_UPLOAD_MB` | `10` | The largest photo or file, in MB. More than 25 has no effect, because the proxy stops larger ones |

## Performance and sessions

| Line | Default | Meaning |
| --- | --- | --- |
| `SESSION_ABSOLUTE_HOURS` | `12` | After this many hours, everybody signs in again, even without a pause |
| `WEB_WORKERS` | `2` | How many processes answer requests, each with 4 threads. Two are enough for an office. More need more memory, and `web` may use 768 MB |

## Email

Explained in [Set up email](../server/email.md). Email is off while `MAIL_HOST` is empty. Run `./scripts/setup.sh` after changing these, because it turns the container for email on or off.

| Line | Default | Meaning |
| --- | --- | --- |
| `MAIL_HOST` | empty | The name of your mail server |
| `MAIL_PORT` | `587` | Its port |
| `MAIL_SECURITY` | `starttls` | `starttls`, `ssl`, or `none` |
| `MAIL_USER` | empty | The account that signs in |
| `MAIL_FROM` | `inventory@example.com` | The sender that people see |
| `COMPOSE_PROFILES` | written by `setup.sh` | Don't edit this. It is `email` when email is on |

## An example

An office with a VPN, its own certificate, and backups on a second disk:

```
SITE_HOST=inventory.example.com
BIND_ADDRESS=0.0.0.0
HTTPS_PORT=443
HTTP_PORT=80
ALLOWED_NETWORKS=192.168.10.0/24 100.64.0.0/10
TLS_MODE=files
TIME_ZONE=Europe/Berlin
BACKUP_PATH=/mnt/backups
MAIL_HOST=
MAX_UPLOAD_MB=10
```

A line that is missing uses its default, except `SITE_HOST`. Without that one, Docker stops with “Run scripts/setup.sh first”.

## Secret files

No password belongs in `.env`. They are in the folder `secrets/`, each in a file of its own, and only the owner of the folder can open it.

| File | Made by | What it is for |
| --- | --- | --- |
| `db_admin_password` | `setup.sh` | The administrator of the database |
| `db_password` | `setup.sh` | The account of the application in the database |
| `django_secret_key` | `setup.sh` | Signs sessions and forms |
| `field_encryption_key` | `setup.sh` | Encrypts the keys for two-step sign-in |
| `mail_password` | `setup.sh`, empty | Yours to fill in, for email |

The application refuses to start if one of the first four is missing. [Change a secret](../server/security.md#change-a-secret) explains how to replace them.

## Your own changes to the containers

Put them in a file `docker-compose.override.yml`. Docker adds it to `docker-compose.yml` by itself. An update never touches this file, and it is included when you save the server's own files. For example, to give the database more memory:

```yaml
services:
  db:
    mem_limit: 2g
```
