# Contributing

Problems, ideas, packs and changes are welcome.

- **A problem or an idea:** open an issue. Don't include passwords, `.env`, backups, or data and screenshots from a real inventory. For security problems, see [SECURITY](SECURITY.md).
- **A ready-made pack:** put it in `src/inventory/ready_packs/` as described in [Pack format](wiki/reference/pack-format.md). Keep brands, people and part numbers out of it. The tests check it by themselves.
- **A change to the code:** open an issue first if it is more than a small fix, so that nobody does work that doesn't fit.

## Working on the code

You need Python 3.13 and PostgreSQL 16 or newer, with its command-line tools on the path. See Development in the [README](README.md#development).

Before you open a pull request:

```
cd src
python manage.py test
python manage.py makemigrations --check
ruff check ..
python ../memory/refresh.py
```

The last one updates the notes on the code in `memory`. For a change that others should know about, also [write a short note on it](memory/how-to/How%20to%20write%20history.md). If people see or do something differently, correct the page in the [wiki](wiki/README.md) too. Agents follow [AGENTS](AGENTS.md).

What matters here:

- The rules live in `services.py`. Views, commands and imports go through them, and never write to the models.
- Every change people make is recorded in the audit log.
- Pages work without JavaScript, on a phone, with the largest text, and with the content security policy: no inline styles or scripts.
- No outside services. The application works without internet.
- Texts are short and plain, and say what to do next.
- A new page goes into the lists in `tests/test_access.py`. The test fails until you do, on purpose.

[Decisions](docs/decisions.md) has the decisions behind all this. By contributing you agree that your work is published under the [MIT licence](LICENSE).
