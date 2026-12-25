# Application architecture

[Wiki](../README.md) › Reference

How the application is built: its containers, how they talk to each other, and how the code is divided. This page is for administrators who want to know what runs on their server, and for developers. You don't need it to use the inventory.

## In short

It is one web application, written in Python with Django 5, and a PostgreSQL 17 database. There are no microservices, no message queue and no cache server. Each part that could be left out is left out, because everything that runs has to be understood, updated and secured by somebody.

## The containers

```mermaid
flowchart TB
  U["Browsers and phones"]
  MS["Your mail server"]
  subgraph server ["Your server"]
    P["<b>proxy</b><br/>Caddy, HTTPS"]
    W["<b>web</b><br/>Django, Gunicorn"]
    S["<b>scheduler</b><br/>backups, command line"]
    M["<b>mailer</b><br/>only if email is on"]
    D[("<b>db</b><br/>PostgreSQL")]
    MV[("photos<br/>and files")]
    B[("backups<br/>folder")]
  end
  U -- "HTTPS, port 443" --> P
  P -- "HTTP, port 8000" --> W
  W -- "port 5432" --> D
  S --> D
  M --> D
  M -- "SMTP" --> MS
  W --- MV
  S --- MV
  S -- "writes" --> B
  W -. "only reads" .-> B
```

| Container | What it does | Data it can touch |
| --- | --- | --- |
| **proxy** | Accepts connections from outside, checks the network that they come from, and handles the encryption. The only one with open ports | Its certificates |
| **web** | Makes the pages, and answers each click | Database, photos. Backups: only reading |
| **scheduler** | Makes the nightly backup, carries out restores from the browser, tidies up once an hour, and runs `./inventoryctl` | Database, photos, backups |
| **migrate** | Runs once at each start, brings the database to the form of this version, and ends | Database |
| **mailer** | Sends reports by email. Only exists if email is set up | Database |
| **db** | Stores the data | Its own volume |

*web*, *scheduler*, *migrate* and *mailer* are the same program, started with different commands. It is built on your server from the files that you downloaded.

## The networks

The containers can't all reach each other. They are on four separate networks:

```mermaid
flowchart TB
  OUT(["Your devices"]) -- "network <b>edge</b>" --> P["proxy"]
  P -- "network <b>app</b><br/>no way out" --> W["web"]
  W -- "network <b>data</b><br/>no way out" --> D[("db")]
  S["scheduler"] -- "data" --> D
  M["mailer"] -- "data" --> D
  M -- "network <b>outside</b>" --> MS(["Your mail server"])
```

| Network | Who is in it | Way to the internet |
| --- | --- | --- |
| `edge` | proxy | Yes. This is where your devices come in |
| `app` | proxy, web | No |
| `data` | web, scheduler, migrate, mailer, db | No |
| `outside` | mailer | Yes |

Two things follow from this. The proxy can't reach the database. And if somebody finds a hole in the web application, they can't use it to send your data out, or to load a program from the internet.

## Where the data is

| What | Where | Survives `docker compose down` | In the nightly backup |
| --- | --- | :-: | :-: |
| Database | Volume `db-data` | Yes | Yes |
| Photos and files | Volume `media` | Yes | Yes |
| Certificate authority | Volume `caddy-data` | Yes | No. It is in the [server files](../server/maintenance.md#save-the-servers-own-files) |
| Configuration and secrets | `.env`, `secrets/`, `certs/` | Yes | No. The same |
| Backups | The folder in `BACKUP_PATH` | Yes | |

The names of the volumes start with `branch-inventory`, an older name of the application. It stays, because a new name would mean new, empty volumes.

## What happens at a click

Sara takes a firewall. This is the way of her click through the application:

```mermaid
sequenceDiagram
  actor Sara
  participant P as proxy
  participant V as View
  participant S as Service
  participant D as Database
  Sara->>P: POST /b/4/do/take
  P->>P: Is the device in an allowed network?
  P->>V: Passes it on
  V->>V: Signed in? Is the form genuine?
  V->>V: Is the form filled in correctly?
  V->>S: take(actor, item, …)
  S->>S: Does this actor have the permission?
  rect rgba(128, 128, 128, 0.15)
    Note over S,D: One transaction: all of it, or nothing
    S->>D: Lock the item
    S->>D: Is it still there?
    S->>D: Stock 1 to 0, new entry “in use”
    S->>D: Entry in the audit log
  end
  S-->>V: Done
  V-->>Sara: “Took FortiGate 60F #1.”
```

- **The rules are in one place:** the services, in files called `services.py`. The pages and the command line only collect what somebody wants, and call a service. That is why `./inventoryctl` can't do anything that breaks a rule of the browser.
- **An *actor*** is who is doing something, and from where. Each service needs one, so nothing can happen anonymously.
- **The entry in the audit log is part of the same transaction.** There is no change without an entry, and no entry without a change.

## The parts of the code

| Folder in `src/` | What is in it |
| --- | --- |
| `accounts` | Users, roles, permissions, signing in, two-step sign-in, remembered devices |
| `inventory` | Categories, models, items, groups, locations, stock, loans, search, import and export, scanning, packs |
| `documents` | Reports and labels as PDF, and the queue for email |
| `audit` | The audit log |
| `core` | Settings, backups, the scheduler, the health check, the command line, security headers |
| `config` | The configuration of Django and of the web server |
| `templates`, `static` | The pages, styles, scripts, fonts and icons |
| `tests` | The automatic tests |

Everything that a page needs is served by the application itself: fonts, icons, styles and scripts. The pages load nothing from other servers, so they work without internet.

[Contributing](../../CONTRIBUTING.md) explains how to set up a copy for development. [Decisions](../../docs/decisions.md) has the reasons behind the larger choices.
