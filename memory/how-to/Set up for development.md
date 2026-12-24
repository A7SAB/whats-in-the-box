---
kind: how-to
tags: [how-to]
---

# Set up for development

You need Python 3.13, and PostgreSQL 16 or newer with `pg_dump`, `pg_restore` and `psql` on the path.

```
python3 -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements.txt
export DJANGO_DEBUG=1 DJANGO_SECRET_KEY=dev FIELD_ENCRYPTION_KEY=dev
export DB_HOST=127.0.0.1 DB_USER=... DB_PASSWORD=...
cd src && python manage.py migrate && python manage.py runserver
python manage.py test
python manage.py makemigrations --check
ruff check ..
```

The database user must be allowed to make databases, for the [Tests](Tests.md). Then make an account with `python manage.py ctl create-admin yourname`. See [Contributing](../../CONTRIBUTING.md) and [How to change things](How%20to%20change%20things.md).
