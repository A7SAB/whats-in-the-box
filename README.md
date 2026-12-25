<img src="src/static/logo-wordmark.svg" alt="What's in the Box" width="420">

A small, self-hosted inventory for an office, a lab, a workshop or a school. It answers three questions: what do we have, how many, and where is it?

### 📖 [Read the manual](https://a7sab.github.io/whats-in-the-box/)

It explains everything step by step, with pictures. You don't need to know the application, or read any code.

| You want to | Start here |
| --- | --- |
| Scan a label, find something or take it | [Your first scan](https://a7sab.github.io/whats-in-the-box/start/first-scan/) |
| Set up the inventory for your team | [Set up an equipment room](https://a7sab.github.io/whats-in-the-box/start/set-up-an-equipment-room/) |
| Install it on a server | [Install the server](https://a7sab.github.io/whats-in-the-box/server/install/) |
| Understand how it all fits together | [How the inventory is organised](https://a7sab.github.io/whats-in-the-box/concepts/how-it-fits-together/) |
| Solve a problem, or look up a message | [What a message means](https://a7sab.github.io/whats-in-the-box/problems/messages/) |

**On this page:** [How it looks](#how-it-looks) · [Install](#install) · [Everyday commands](#everyday-commands) · [Development](#development)

<img src="docs/images/dashboard.png" alt="The dashboard: a search box, a shelf for each category with what is on it, and what needs attention" width="900">

It runs on one Linux server with Docker, works without internet access once installed, and needs no outside services.

**What it does**

- Searches by name, brand, model, serial or part number, category, group or place, and saves the filters you use often.
- Keeps stock in several places per item, with low-stock warnings, photos and PDFs.
- Follows rooms, the cabinets and shelves in them, and the boxes and drawers in those. Gives each one a number and a QR label. Anyone can scan to see what is inside; putting in and taking out needs an account.
- Has four roles, from View Only to Administrator, and lets you make your own. Adds optional two-step sign-in and an audit log that can't be edited.
- Keeps shared details once per model. Five identical firewalls are one model with five numbered pieces; a box of pens is only counted.
- Asks only for a name. Serial numbers and other details can wait, unless you make them required for a category.
- Starts you off with [packs](wiki/administration/packs.md): ready-made lists for IT, university labs, electronics labs, workshops, offices, studios, clinics and kitchens. Add your own packs and logos, or share yours.
- Collects things from any category in groups, such as “Spares” or “New branch kit”.
- Prints labels at the size you choose, or as narrow strips for shelf edges, and builds A4 reports, with a preview, print and email.
- Tracks who has what, with names only for those who should know. Things people use come back; things given out leave the list.
- Lets people register their own things, apart from the company's stock.
- Backs itself up daily. The inventory and the server configuration can also be saved and restored separately.
- Imports and exports CSV.
- Shows your own name and logo.
- Offers seven colour themes in light and dark, seven fonts and four text sizes.

## How it looks

The people, brands, serial numbers and addresses in these pictures are made up.

**Scan a shelf with your phone.** Anyone sees what is inside, without signing in. To take something, sign in, tick it and say what it is for. My items shows what you still have to put back.

<img src="docs/images/phone-scan.png" alt="Three phone screens: a shelf after scanning its label, taking a notebook from it, and the My items page" width="900">

**Find anything in the catalogue.** One line per model, which opens to show every piece, where it is or who has it.

<img src="docs/images/catalogue.png" alt="The catalogue with filters on top; the PLA filament is open and shows each color, with its count and condition" width="900">

**Print QR labels** at any size, with a preview of the real A4 pages.

<img src="docs/images/labels.png" alt="The label page, with a preview of QR labels for rooms, shelves, boxes and drawers" width="900">

More pictures, and how to do everything, are in the [manual](https://a7sab.github.io/whats-in-the-box/).

## Install

This is the short version. [Install the server](https://a7sab.github.io/whats-in-the-box/server/install/) explains each step, and what to do if one fails.

You need a Linux server with Docker Engine and Docker Compose 2.24 or newer, 2 GB of memory, and internet access for the first build.

1. Clone this repository on the server and open the folder.
2. Run `./scripts/setup.sh`. It asks for the name or IP address people will type, and creates `.env` and the secret files. You can change the address later in the browser, under Settings.
3. Check `.env`. In particular, set `TIME_ZONE`, and `BACKUP_PATH` to a different disk or a mounted network share.
4. Start it: `docker compose up -d --build`
5. Create your account: `./inventoryctl create-admin yourname`
6. Make sure the name from step 2 points to the server, in your DNS or router. See [Address and certificate](wiki/server/address-and-certificate.md).
7. Install the certificate on your devices, as described next.

**There is no default username or password.** You choose both in step 5, and give everyone else an account of their own.

### Certificate

The server makes its own HTTPS certificate, so it works without internet. Devices don't trust it until you install its root certificate once:

```
docker compose cp proxy:/data/caddy/pki/authorities/local/root.crt inventory-root.crt
```

- **Windows:** open the file, Install Certificate, Local Machine, Trusted Root Certification Authorities. Group Policy can do this for a whole office.
- **iPhone, iPad:** send the file to the device, install it under Settings, General, VPN & Device Management, then switch it on under General, About, Certificate Trust Settings.
- **Android:** Settings, Security, Encryption & credentials, Install a certificate, CA certificate.

If you have your own certificate, save it as `certs/site.crt` and `certs/site.key`, set `TLS_MODE=files` in `.env`, and skip this step. For phones this is the easier route.

## Everyday commands

| Task | Command |
| --- | --- |
| See that everything is well | `./inventoryctl health` and `docker compose ps` |
| Read the logs | `docker compose logs -f web` |
| Back up now | `./inventoryctl backup create` |
| Save the server's own files | `./scripts/backup-server-files.sh` |
| Update to a new version | `git pull`, then `./scripts/update.sh` |
| Stop, keeping all data | `docker compose down` |

Never add `-v` to `docker compose down`: that deletes the database.

The folder, containers and data volumes are still called `branch-inventory`, the project's first name, so that updates keep their data.

## Documentation

- **[The manual](https://a7sab.github.io/whats-in-the-box/)**: tutorials, explanations with diagrams, steps for each task, a complete reference, and the error messages with their causes. It has a menu and a search
- [The same pages in this repository](wiki/README.md), to read without the website or to correct
- [Decisions behind the code](docs/decisions.md)
- [Changes in each version](CHANGELOG.md)

## Development

```
python3 -m venv .venv && . .venv/bin/activate && pip install --require-hashes -r requirements.txt
export DJANGO_DEBUG=1 DJANGO_SECRET_KEY=dev FIELD_ENCRYPTION_KEY=dev DB_HOST=127.0.0.1 DB_USER=... DB_PASSWORD=...
cd src && python manage.py migrate && python manage.py runserver
python manage.py test
```

The database user needs the right to create databases for the tests, and `pg_dump`, `pg_restore` and `psql` must be on the path. After changing a palette in `core/appearance.py`, run `python manage.py build_assets`. `scripts/security-check.sh` runs the linter and the vulnerability scans.

See [CONTRIBUTING](CONTRIBUTING.md) before you change something, and [Decisions](docs/decisions.md) for the decisions behind the code. Report security problems [privately](SECURITY.md).

## Help from Claude

[`skills/inventory-packs`](skills/inventory-packs/SKILL.md) is a skill for Claude that makes packs, brings them up to date and corrects ones that were refused. Zip that folder and add it to your skills in Claude, or keep it in `.claude/skills/` for Claude Code. The Packs page also gives you a text to paste into any assistant.

## Licence

[MIT](LICENSE). The fonts, icons and Bootstrap have their own licences, in `licenses/`.
