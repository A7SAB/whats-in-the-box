---
kind: how-to
tags: [how-to]
---

# Make a release

1. Change `APP_VERSION` in [config.settings](../code/config.settings.md).
2. Change the image tag in `docker-compose.yml`, `scripts/security-check.sh` and `.github/workflows/checks.yml`. Set `PREVIOUS` there to the last release.
3. Write in [the changes](../../CHANGELOG.md) what people notice, not what the code does. Say what to do after updating.
4. Update the [wiki](../../wiki/README.md) with the version at its top, the guides, [the decisions](../../docs/decisions.md) and [Version history](../project/Version%20history.md). In [History](../history/History.md), change `next` to the new version, and run `python memory/refresh.py`.
5. Run all [Tests](Tests.md), `makemigrations --check` and ruff.
6. Try the update on a filled database of the last release. Compare the records before and after.
7. Merge to `main`, which is what people deploy, and tag it, such as `v1.6.1`. The [Checks on GitHub](Checks%20on%20GitHub.md) and going back to an earlier version need the tags.

On a server: `git pull`, then `./scripts/update.sh`. It makes a backup first. Going back means restoring that backup, because the database changed: [see the guide](../../wiki/server/update.md).
