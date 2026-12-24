# Handover

State of the project on 24 December 2026, version 1.4.0. Read this first when you continue, with or without Claude.

## What it is

“What's in the Box” is a self-hosted inventory for one company branch: what we have, how many, where. Django 5.2 LTS, PostgreSQL, Caddy, Docker Compose. No cloud services, no internet needed after installation. The original brief is the 16-section project specification; everything in it is built.

## What is built

| Area | Contents |
| --- | --- |
| Inventory | Categories with pictures, models with numbered pieces or counted stock, free groups, several locations per item, low stock, photos and PDFs, search, combined and saved filters, CSV in and out |
| Boxes and drawers | Numbered, with QR labels. Scanning opens Put, Take and Check. Unknown things go to “Unsorted” |
| Lending | Who has it, when it is due, overdue list |
| Printing | Labels at a chosen size, reports with ticked details, all on A4 with a real preview. Reports can be emailed |
| Access | View Only, Standard User, Inventory Manager, Administrator, and own roles. Two-step sign-in. Phones that stay signed in, with limited rights |
| Look | 7 themes in light and dark, 7 fonts, 4 text sizes, own name and logo |
| Backups | Everything (daily), inventory only, server configuration, server files. All restorable |
| Command line | `./inventoryctl` for users, items, locations, CSV, backups, health |

## Decisions worth knowing

- **Standard User** does everything except accounts, roles, settings, backups and the audit log. That was the owner's request. Deleting items is included.
- **Category, model, piece.** The table for a model is called `Product`, because `Model` means something else in Django. `Item` is one piece (it has a `number`) or one counted record (it hasn't). `Item` kept its ids, so stock, loans, files, history and old addresses stay linked.
- **Only the name is required.** A category can ask for more. People typed gibberish to get past required fields, so be careful with new ones.
- **The upgrade from 1.3 is a plain function**, `inventory/upgrade_to_1_4.py`. The migration uses it, and so does restoring an inventory from 1.2 or 1.3. Don't let it use the models: they will change.
- **Scanning a label needs no account for looking**, at the owner's request. The address has a random code, `/b/14-XXXXXXXXXX`; the plain `/b/14` asks for a sign-in.
- **There is no default administrator.** `./inventoryctl create-admin` makes the first one.
- **Location numbers are database ids.** They are printed on labels, so they must never change or be reused. The inventory restore keeps them.
- **Rules live in `services.py`.** Browser, command line and CSV all go through them. Never write to the models from a view.
- **The web container has no way out and can't write backups.** It queues work; `scheduler` and `mailer` carry it out.
- **The page layout depends on the reader's text size.** `narrow.css` and `phone.css` are loaded with a width that the server calculates.
- **No inline styles or scripts.** The content security policy forbids them, and a test checks it.
- **Names:** the folder, containers and volumes are still called `branch-inventory`. Renaming them would disconnect existing data.

## How it was tested

- 248 automated tests, all passing on PostgreSQL 16 and, on GitHub, on 17.
- The upgrade to 1.4.0 on filled databases from 1.2.0 and 1.3.0 and on an empty one. Stock, loans, files, locations, serial numbers, users and history were compared before and after. Full, inventory-only and configuration backups from 1.2 and 1.3 were restored, and 1.4.0 was taken back to 1.3.0.
- GitHub installs the previous release from the real `docker-compose.yml` with the official images, fills it, updates it with `scripts/update.sh`, and goes back again, on every push.
- For 1.3.0, on the real compose file with every restriction on: upgrades from 1.1.1 and 1.2.0 with data, email to a test mail server, both partial restores in a browser, rebuilding on empty servers in two ways (with 1.2.0), and printed labels that keep working after the server's IP address changes.
- Every page of 1.3.0 at ten phone, tablet and text-size combinations in Chrome. The 33 pages that 1.4.0 changed: at 320 and 390 px, with normal and the largest text, light and dark, and OpenDyslexic.
- Printed pages measured from the PDF: A4, and the smallest label read back from a 300 dpi image.

## Not tested, or still open

1. **Real phones and Safari**, real printers, and a real mail server with STARTTLS and a password.
2. **Pillow CVE-2026-137940** has no fix yet. It isn't reachable from this application; see `scripts/security-check.sh`.
3. The interface is in English. Arabic text works everywhere, but the menus aren't translated.

## Ideas that were not built

A camera scanner inside the page, a reminder email for overdue loans, history for ordinary users, an Arabic interface.

**Last built:** version 1.4.0, planned in [docs/plan-1.4.0.md](docs/plan-1.4.0.md).

## The repository

- `main` is what you deploy. Each release has a tag, such as `v1.3.0`. Version 1.4.0 is on the branch `v1.4.0-work` until the owner approves it; then merge it and tag it `v1.4.0`.
- Nothing that belongs to one server is in it: `.env`, `secrets/`, `certs/` and backups are ignored. Keep it that way, and keep the repository private.
- GitHub runs `.github/workflows/checks.yml` on every push and every Monday. On 24 December 2026 the application's own image is clean, after removing pip. The security job is still red because of the two official images: `gosu` in `postgres:17-trixie` (its maintainer doesn't rebuild for findings that can't affect it) and Alpine packages and Caddy itself in `caddy:2-alpine`, which need newer official images. Nothing is hidden: the exceptions are the owner's decision.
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
- New version: change `APP_VERSION` in `config/settings.py` and the image tag in `docker-compose.yml`, `scripts/security-check.sh` and `.github/workflows/checks.yml`. There, set `PREVIOUS` to the last release.
