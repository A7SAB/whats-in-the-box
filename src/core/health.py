"""Checks used by `inventoryctl health`."""
import os
import shutil
from datetime import timedelta

from django.conf import settings
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.utils import timezone

from . import backups
from .models import SiteSettings


def check():
    """A list of (name, "ok" / "warning" / "error", detail)."""
    results = []
    try:
        with connection.cursor() as cursor:
            cursor.execute("SHOW server_version")
            results.append(("Database", "ok", f"PostgreSQL {cursor.fetchone()[0].split()[0]}"))
        executor = MigrationExecutor(connection)
        pending = len(executor.migration_plan(executor.loader.graph.leaf_nodes()))
        results.append(("Migrations", "error", f"{pending} not applied") if pending
                       else ("Migrations", "ok", "up to date"))
    except Exception as exc:  # any database problem is the finding here
        return [("Database", "error", type(exc).__name__)]
    if results[-1][1] == "error":
        return results

    for label, folder in (("Attachments", settings.MEDIA_ROOT), ("Backups folder", settings.BACKUP_ROOT)):
        if not os.path.isdir(folder):
            results.append((label, "error", "folder is missing"))
        elif not os.access(folder, os.W_OK):
            results.append((label, "error", "folder is not writable"))
        else:
            free = shutil.disk_usage(folder)
            percent = free.free * 100 // free.total
            results.append((label, "ok" if percent >= 10 else "warning", f"{percent}% of the disk is free"))

    site = SiteSettings.load()
    newest = next(iter(backups.list_backups()), None)
    if newest is None:
        results.append(("Latest backup", "warning", "none yet"))
    else:
        age = timezone.now() - newest["made"]
        old = site.backup_enabled and age > timedelta(hours=26)
        results.append(("Latest backup", "warning" if old else "ok",
                        f"{newest['name']}, {int(age.total_seconds() // 3600)} hours old"))
    return results
