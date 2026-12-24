# Plan for 1.4.0: models, pieces, groups and filters

**Status:** planned, no code written yet. The owner read the plan, said OK and asked for a new session to build it. Read `HANDOVER.md` first.

## Why

Feedback from real use of 1.3.0:

- Adding five identical FortiGate 40Fs means typing the same details again. Shared details should be entered once and reused.
- Model number and serial number must be optional. People were typing gibberish to get past them. Cause: the built-in “Device” type (migration `0004_type_defaults`) requires serial, manufacturer and model number, and is the usual type of Firewalls, Switches and Access Points.
- Groups and filters are too weak, and the hierarchy should make sense.

## What was agreed

```
Category    Firewalls
  Model     FortiGate 40F     shared details; this is the “template”
    Piece   #1  serial …      Shelf A2
    Piece   #2  no serial     Box 7
```

1. **Category** says what to ask for, and whether things are tracked piece by piece or only counted (cables, pens).
2. **Model** holds what is shared: name, brand, model number, part number, photo, usual location, unit, low-stock warning.
3. **Piece** holds what differs: location, who has it, and a serial number if known.
4. **Fast adding:** pick a model, type 5, choose a place, save. Serials can be added then, later or never. A new model or category can be created from the same form, like on a FortiGate.
5. **Only the name is required.** An administrator can still require a detail for a category.
6. **Shorter list:** one row per model with its total; it opens to show the pieces.
7. **Groups cross categories** (“Spares”, “New branch kit”). An item can be in several, or in none.
8. **Combined filters:** category, brand, model, group, location, in stock or lent, missing serial. Filters can be saved.
9. **“Object type” disappears** from the interface; its extra details move to the category.
10. **Existing data:** a backup first, then matching items are combined under one model. Quantities, history, loans and printed QR labels stay.

## Suggested approach (not discussed with the owner)

- Keep the `Item` table as the piece, or as the counted stock, and add a new table above it for the model. Stock, loans, attachments and audit entries then keep their links, and old `/items/<id>` addresses keep working.
- Match for merging: same category, name, brand, model number and part number, ignoring capitals and outer spaces. Keep differing descriptions and notes on the piece. Never add up or drop anything.
- An existing item with quantity 5 stays one counted record, with a “Split into pieces” action. Don't invent pieces during the upgrade.
- Pieces without a serial need a stable number (#1, #2) that is never reused. A serial, once entered, must still be unique.
- Built-in Device rules become optional. Requirements that an administrator set on their own types or categories are kept.
- Old groups become free groups with the same members. Drop the automatic “General” ones. If two categories have a group with the same name, name them “Category – Group”.
- Split it into commits: data model and migration, services, forms, list and filters, then the rest below.

## Places that depend on items, types or groups

`services.py`, `search.py`, `forms.py`, `views.py`, `scan.py` (Put, Take, Check, public page), `csv_io.py`, `core/archives.py`, `core/management/commands/ctl.py`, `documents/` (labels, reports, email), dashboard, audit names, the guides.

## Must keep working

- Restoring **1.2 and 1.3** backups: full, inventory-only and configuration.
- Importing CSV files exported by 1.3.
- The public shelf page shows names and quantities only, never serial numbers.
- All rules stay in the services, with permission checks and audit entries. View Only can't change anything.
- Remembered phones keep their limited rights.
- Location numbers and label codes never change.

## Also fix: the red “Checks” on GitHub

The first runs (24 December 2026) passed all 224 tests on the official PostgreSQL 17 image, with 1 skipped. The security job failed: the scanner reports 5 high findings in `msgpack`, `setuptools` and `urllib3`. None is in `requirements.txt`. They match the copies bundled inside `pip` 26.2.2, which is in the image twice (system and `/venv`) but never used while the app runs. Remove both copies of pip from the final image, then confirm that the build, the start and the scan still work. The script stopped there, so `postgres` and `caddy` haven't been scanned yet.

## Done when

- The upgrade is tested on a filled 1.3.0 database, with counts, stock, loans, attachments and history compared before and after, and also on an empty one.
- The checks on GitHub are green.
- All tests pass (224 in 1.3.0, plus new ones), and `makemigrations --check` is clean.
- Phone layout is checked at 320 and 390 px, with large text and in dark themes.
- Backup, restore and rollback to 1.3.0 are rehearsed.
- `APP_VERSION`, the image tag in `docker-compose.yml`, `HANDOVER.md` and the guides say 1.4.0.

Work on the `v1.4.0-work` branch. `main` changes only when the owner approves.
