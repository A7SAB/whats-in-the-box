# Handover

State of the project on 24 December 2026, version 1.3.0. Read this first when you continue, with or without Claude.

## What it is

“What's in the Box” is a self-hosted inventory for one company branch: what we have, how many, where. Django 5.2 LTS, PostgreSQL, Caddy, Docker Compose. No cloud services, no internet needed after installation. The original brief is the 16-section project specification; everything in it is built.

## What is built

| Area | Contents |
| --- | --- |
| Inventory | Categories with pictures, groups, object types with their own required details, several locations per item, low stock, photos and PDFs, search, CSV in and out |
| Boxes and drawers | Numbered, with QR labels. Scanning opens Put, Take and Check. Unknown things go to “Unsorted” |
| Lending | Who has it, when it is due, overdue list |
| Printing | Labels at a chosen size, reports with ticked details, all on A4 with a real preview. Reports can be emailed |
| Access | View Only, Standard User, Inventory Manager, Administrator, and own roles. Two-step sign-in. Phones that stay signed in, with limited rights |
| Look | 7 themes in light and dark, 7 fonts, 4 text sizes, own name and logo |
| Backups | Everything (daily), inventory only, server configuration, server files. All restorable |
| Command line | `./inventoryctl` for users, items, locations, CSV, backups, health |

## Decisions worth knowing

- **Standard User** does everything except accounts, roles, settings, backups and the audit log. That was the owner's request. Deleting items is included.
- **Serial numbers are decided per category** (not needed, optional, required). Required means one record per piece. An object type can also insist, for objects that need one everywhere.
- **Scanning a label needs no account for looking**, at the owner's request. The address has a random code, `/b/14-XXXXXXXXXX`; the plain `/b/14` asks for a sign-in.
- **There is no default administrator.** `./inventoryctl create-admin` makes the first one.
- **Location numbers are database ids.** They are printed on labels, so they must never change or be reused. The inventory restore keeps them.
- **Rules live in `services.py`.** Browser, command line and CSV all go through them. Never write to the models from a view.
- **The web container has no way out and can't write backups.** It queues work; `scheduler` and `mailer` carry it out.
- **The page layout depends on the reader's text size.** `narrow.css` and `phone.css` are loaded with a width that the server calculates.
- **No inline styles or scripts.** The content security policy forbids them, and a test checks it.
- **Names:** the folder, containers and volumes are still called `branch-inventory`. Renaming them would disconnect existing data.

## How it was tested

- 224 automated tests on PostgreSQL 16, all passing.
- The real `docker-compose.yml`, with every restriction on: install, upgrades from 1.1.1 and 1.2.0 with data, email to a test mail server, both partial restores in a browser, rebuilding on empty servers in two ways (with 1.2.0), and printed labels that keep working after the server's IP address changes.
- Every page at ten phone, tablet and text-size combinations in Chrome.
- Printed pages measured from the PDF: A4, and the smallest label read back from a 300 dpi image.

## Not tested, or still open

1. **The official Docker images.** Docker Hub wasn't reachable, so stand-ins with PostgreSQL 16 were used. Try the first installation on a spare machine. The PDF engine's system packages in the `Dockerfile` are part of this.
2. **Real phones and Safari**, real printers, and a real mail server with STARTTLS and a password.
3. **Pillow CVE-2026-137940** has no fix yet. It isn't reachable from this application; see `scripts/security-check.sh`.
4. The interface is in English. Arabic text works everywhere, but the menus aren't translated.

## Ideas that were not built

A camera scanner inside the page, a reminder email for overdue loans, history for ordinary users, an Arabic interface.

**Next up:** version 1.4.0, planned in [docs/plan-1.4.0.md](docs/plan-1.4.0.md).

## The repository

- `main` is what you deploy. Each release has a tag, such as `v1.3.0`.
- Nothing that belongs to one server is in it: `.env`, `secrets/`, `certs/` and backups are ignored. Keep it that way, and keep the repository private.
- GitHub runs `.github/workflows/checks.yml` on every push and every Monday. The tests pass there; the security job is red for now, see the 1.4.0 plan. The security job fails when a scanner finds something serious in the official images; that is a notice to update, not a broken build.
- No licence file is included. Without one, nobody else may reuse the code, which is right for a private project.

## Working on it

```
export DJANGO_DEBUG=1 DJANGO_SECRET_KEY=dev FIELD_ENCRYPTION_KEY=dev DB_HOST=127.0.0.1 DB_USER=... DB_PASSWORD=...
cd src
python manage.py migrate && python manage.py runserver
python manage.py test
ruff check ..
```

- New page: add it to `tests/test_access.py`, or that test fails. This is deliberate.
- New permission: add it to `accounts/capabilities.py`, plus a migration for the built-in roles on existing installations.
- New icon: add its Lucide name to `inventory/icons.py`, then `python manage.py build_assets --icons path/to/lucide-static/icons`.
- New audit action: add it to `audit/log.py`.
- New version: change `APP_VERSION` in `config/settings.py` and the image tag in `docker-compose.yml`, `scripts/security-check.sh` and `.github/workflows/checks.yml`.
