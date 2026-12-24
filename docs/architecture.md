# Architecture

## Overview

One Django application, split into modules, with PostgreSQL beside it. No microservices, no message broker, no cache server.

```mermaid
flowchart LR
  U[Browser or phone] -- HTTPS --> P[proxy: Caddy]
  P -- edge / app networks --> W[web: Django, Gunicorn]
  W -- data network --> D[(db: PostgreSQL)]
  S[scheduler: backups, CLI] -- data network --> D
  W --- M[(media volume)]
  S --- M
  S -- writes --> B[(backups folder)]
  W -. reads only .-> B
```

| Container | Job | Can reach |
| --- | --- | --- |
| proxy | HTTPS, network filter | web |
| web | Pages | db |
| scheduler | Daily backups, backups requested in the browser, housekeeping, command line | db |
| migrate | Applies migrations at start, then exits | db |
| db | PostgreSQL 17 | nothing |

Only the proxy publishes ports. The `app` and `data` networks have no route to the internet.

## Modules

| Module | Contents |
| --- | --- |
| `accounts` | Users, roles, capabilities, sign-in, rate limits, two-step sign-in, remembered devices |
| `inventory` | Categories, groups, locations, items, stock, files, search, CSV, scanning |
| `audit` | The append-only log |
| `core` | Settings, appearance, backups, scheduler, health, command line, security headers |

Rules live in `services.py` files. Views and the command line only collect input and call them. Every service takes an `Actor` (who, and from where), checks the capability, validates, changes the data and writes the audit entry in one transaction.

## Database

```mermaid
erDiagram
  CATEGORY ||--o{ GROUP : has
  GROUP ||--o{ ITEM : has
  ITEM ||--o{ STOCK : "is kept as"
  LOCATION ||--o{ STOCK : holds
  ITEM ||--o{ ATTACHMENT : has
  ROLE ||--o{ USER : has
  ROLE }o--o{ CAPABILITY : grants
  USER }o--o{ CAPABILITY : "extra"
  USER ||--o{ DEVICE : remembers
  USER ||--o{ RECOVERY_CODE : has
  USER ||--o{ AUDIT_EVENT : causes
```

| Table | Main columns | Rules kept by the database |
| --- | --- | --- |
| category | name, icon, colour, is_archived | name unique, ignoring case |
| group | category, name, is_archived | unique in its category; category can't be deleted while used |
| location | kind (place, box, drawer), room, spot, checked_at, checked_by | room and spot unique together; its id is the number on the label and is never reused |
| item | group, name, description, unit, manufacturer, model, part and serial number, notes, low_stock_at, version | trigram indexes on every searched column |
| stock | item, location, quantity | one row per pair; quantity never below zero |
| attachment | item, file, name, content_type, size | removed with its item |
| user | username, email, role, password (Argon2id), encrypted two-step secret, appearance | username and email unique, ignoring case; never deleted, only deactivated |
| device | user, token hash, previous hash, expiry | |
| audit_event | time, actor, name at the time, source, address, action, record, before and after | a trigger rejects UPDATE, DELETE and TRUNCATE |
| site_settings | one row | a check allows only one |

An item's category comes from its group, so the two can never disagree. Its total is the sum of its stock rows, so it can't drift. `version` goes up with every change, which is how two people editing the same item is noticed. Stock changes lock the item row, so two people taking the last one can't both succeed.

Migrations are in `*/migrations/`. They run automatically at start.

## Roles and permissions

Everyone who can sign in can search and view. Everything else is a capability, granted by the person's role or directly to them.

| Capability | View Only | Standard User | Inventory Manager | Administrator |
| --- | :-: | :-: | :-: | :-: |
| Search and view | yes | yes | yes | yes |
| Put, take and check by scanning | | yes | yes | yes |
| Add items | | yes | yes | yes |
| Edit details, photos and files | | yes | yes | yes |
| Change quantities and move stock | | yes | yes | yes |
| Archive and delete items | | yes | yes | yes |
| Import and export CSV | | yes | yes | yes |
| Manage categories and groups | | yes | yes | yes |
| Manage locations, boxes and labels | | yes | yes | yes |
| View the audit log | |  | yes | yes |
| Create accounts, reset passwords, deactivate users | |  |  | yes |
| Change roles and other people's permissions | |  |  | yes |
| Create and download backups | |  |  | yes |
| Change settings | |  |  | yes |

- Nobody can grant, or take over an account with, more than they hold themselves.
- Nobody can change their own role, and the last active administrator can't be removed.
- Capabilities are checked twice on the server: in the view and in the service. A test walks through every address in the application for each role.

## Risks and what is done about them

| Risk | Measure |
| --- | --- |
| Password guessing | Argon2id; 5 tries per account and address, 25 per address, 25 per account, then 15 minutes' wait; same answer for unknown and wrong; optional two-step sign-in |
| Stolen session | HttpOnly, Secure, SameSite cookies with the `__Host-` prefix; idle and absolute limits; deactivating ends sessions at once |
| Lost or shared phone | Remembered devices can only search, put, take and check. Anything else needs the password. Each can be removed by the owner or an administrator |
| Copied device cookie | The token changes at each use; an old one coming back ends the device and is logged |
| Privilege escalation | The rules above |
| SQL injection | Django ORM only; no hand-written queries with user input |
| Script injection | Automatic escaping, and a content security policy without inline code or outside sources |
| Forged requests | CSRF tokens on every form |
| Harmful uploads | Recognised by content; images re-encoded, which removes hidden data and location; random names on disk; served sandboxed and only when signed in |
| Spreadsheet formulas in CSV | Cells that would run as formulas are neutralised on export |
| Tampering with the log | Append-only trigger. A person with full control of the server can still bypass it; keep backups off the server if that matters |
| Break-in through the application | Containers run as an ordinary user, read-only, without Linux capabilities or internet; the database role is not a superuser |
| Lost server or ransomware | Daily verified backups in a separate folder; offline copies |
| Vulnerable libraries | Versions locked with hashes; weekly scans in CI |
| Two people editing | Version check and row locks |
