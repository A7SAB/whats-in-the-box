"""Backing up and restoring the database together with uploaded files.

A backup is one .tar file holding a PostgreSQL dump, every attachment and a
manifest with checksums. A .sha256 file sits beside it so offline copies can be
checked with standard tools.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess  # nosec B404 - fixed commands, no shell
import tarfile
import tempfile
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path

from django.conf import settings
from django.contrib.sessions.models import Session
from django.core.management import call_command
from django.db import connection, connections
from django.db.migrations.loader import MigrationLoader
from django.utils import timezone

from audit.log import record

from .models import BackupJob, SiteSettings

NAME = re.compile(r"^inventory-(\d{8}-\d{6})(?:-\d+)?\.tar$")
FORMAT = 1
LOCK_ID = 724_501


class BackupError(Exception):
    """A message that is safe to show to an administrator."""


def root():
    path = Path(settings.BACKUP_ROOT)
    path.mkdir(parents=True, exist_ok=True)
    return path


def list_backups():
    """Finished backups on disk, newest first."""
    found = []
    for path in root().iterdir():
        match = NAME.match(path.name)
        if match and path.is_file():
            made = timezone.make_aware(datetime.strptime(match[1], "%Y%m%d-%H%M%S"), timezone.get_default_timezone())
            found.append({"name": path.name, "size": path.stat().st_size, "made": made, "path": path})
    return sorted(found, key=lambda b: b["name"], reverse=True)


def find_backup(name):
    if not NAME.match(name):
        return None
    path = root() / name
    return path if path.is_file() else None


def _run(command, **kwargs):
    """Run a PostgreSQL tool. The password travels in the child's environment only."""
    db = settings.DATABASES["default"]
    name = connection.settings_dict["NAME"]
    env = {"PATH": os.environ.get("PATH", ""), "PGHOST": str(db["HOST"]), "PGPORT": str(db["PORT"]),
           "PGUSER": db["USER"], "PGPASSWORD": db["PASSWORD"], "PGDATABASE": name, "LC_ALL": "C.UTF-8"}
    try:
        return subprocess.run(command, env=env, check=True, capture_output=True, text=True, **kwargs)  # nosec B603
    except FileNotFoundError as exc:
        raise BackupError(f"{command[0]} is not installed.") from exc
    except subprocess.CalledProcessError as exc:
        last = (exc.stderr or "").strip().splitlines()[-1:] or ["unknown error"]
        raise BackupError(f"{command[0]} failed: {last[0]}") from exc


def _sha256(path):
    with open(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


@contextmanager
def _exclusive():
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_try_advisory_lock(%s)", [LOCK_ID])
        if not cursor.fetchone()[0]:
            raise BackupError("Another backup or restore is running.")
    try:
        yield
    finally:
        # A restore drops the connection, which releases the lock by itself.
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_unlock(%s)", [LOCK_ID])


def _write_archive(folder):
    media = Path(settings.MEDIA_ROOT) / "attachments"
    stamp = timezone.localtime().strftime("%Y%m%d-%H%M%S")
    target, n = root() / f"inventory-{stamp}.tar", 2
    while target.exists():
        target, n = root() / f"inventory-{stamp}-{n}.tar", n + 1

    dump = folder / "database.dump"
    # The database first: files added meanwhile are then merely unreferenced.
    _run(["pg_dump", "--format=custom", "--no-owner", "--no-privileges", f"--file={dump}"])
    files = {"database.dump": _sha256(dump)}
    attachments = sorted(p for p in media.iterdir() if p.is_file()) if media.is_dir() else []

    partial = target.with_suffix(".partial")
    try:
        with tarfile.open(partial, "w") as tar:
            tar.add(dump, "database.dump")
            for path in attachments:
                try:
                    digest = _sha256(path)
                    tar.add(path, f"attachments/{path.name}")
                except FileNotFoundError:  # deleted by someone while we were running
                    continue
                files[f"attachments/{path.name}"] = digest
            manifest = folder / "manifest.json"
            manifest.write_text(json.dumps({
                "format": FORMAT, "app_version": settings.APP_VERSION, "created": timezone.now().isoformat(),
                "migrations": sorted(".".join(k) for k in MigrationLoader(connection).applied_migrations),
                "files": files}, indent=1))
            tar.add(manifest, "manifest.json")
        with open(partial, "rb") as stream:
            os.fsync(stream.fileno())
        os.chmod(partial, 0o640)
        target.with_suffix(".tar.sha256").write_text(f"{_sha256(partial)}  {target.name}\n")
        partial.rename(target)
    finally:
        partial.unlink(missing_ok=True)
    return target


def run_job(job, actor):
    """Carry out one BackupJob and record how it went."""
    job.status = BackupJob.Status.RUNNING
    job.save()
    try:
        with _exclusive(), tempfile.TemporaryDirectory() as folder:
            path = _write_archive(Path(folder))
    except (BackupError, OSError) as exc:
        job.status, job.error, job.finished_at = BackupJob.Status.FAILED, str(exc), timezone.now()
        job.save()
        record(actor, "backup.failed", job, note=str(exc))
        raise BackupError(str(exc)) from exc
    job.status, job.filename, job.size = BackupJob.Status.DONE, path.name, path.stat().st_size
    job.finished_at = timezone.now()
    job.save()
    record(actor, "backup.created", job, note=path.name)
    apply_retention()
    return path


def create_backup(actor, trigger):
    actor.require("backups.manage")
    return run_job(BackupJob.objects.create(trigger=trigger, requested_by=actor.user), actor)


def request_backup(actor):
    """Queue a backup for the scheduler. The web container never needs write access to backups."""
    actor.require("backups.manage")
    waiting = BackupJob.objects.filter(status__in=["requested", "running"],
                                       requested_at__gt=timezone.now() - timedelta(minutes=30)).first()
    if waiting:
        return waiting
    job = BackupJob.objects.create(trigger=BackupJob.Trigger.MANUAL, requested_by=actor.user)
    record(actor, "backup.requested", job)
    return job


def apply_retention():
    site = SiteSettings.load()
    cutoff = timezone.now() - timedelta(days=site.backup_retention_days)
    removed = []
    for backup in list_backups()[site.backup_keep_minimum:]:
        if backup["made"] < cutoff:
            backup["path"].unlink()
            backup["path"].with_suffix(".tar.sha256").unlink(missing_ok=True)
            removed.append(backup["name"])
    return removed


def _unpack(path, folder):
    """Extract into a new folder and check every file against the manifest."""
    try:
        with tarfile.open(path, "r:") as tar:
            tar.extractall(folder, filter="data")  # nosec B202 - "data" rejects unsafe paths and links
        manifest = json.loads((folder / "manifest.json").read_text())
        files = manifest["files"]
        if manifest["format"] != FORMAT:
            raise BackupError("This backup was made by an incompatible version.")
        present = {str(p.relative_to(folder)) for p in folder.rglob("*") if p.is_file()} - {"manifest.json"}
        if present != set(files) or "database.dump" not in files:
            raise BackupError("The backup is incomplete.")
        for name, digest in files.items():
            if _sha256(folder / name) != digest:
                raise BackupError(f"The backup is damaged: {name} doesn't match its checksum.")
    except (tarfile.TarError, OSError, KeyError, ValueError) as exc:
        raise BackupError("This file is not a valid backup, or it is damaged.") from exc
    return manifest


def verify(path):
    with tempfile.TemporaryDirectory(dir=root()) as folder:
        manifest = _unpack(Path(path), Path(folder))
        _run(["pg_restore", "--list", str(Path(folder) / "database.dump")])
    return manifest


def restore(actor, path):
    """Replace the database and attachments with a backup.

    The database is replaced in one transaction: if anything goes wrong it is
    left exactly as it was. A safety backup is always made first.
    """
    actor.require("backups.manage")
    path = Path(path)
    with tempfile.TemporaryDirectory(dir=root()) as temp:
        folder = Path(temp) / "unpacked"
        folder.mkdir()
        manifest = _unpack(path, folder)
        known = {".".join(key) for key in MigrationLoader(connection).disk_migrations}
        if set(manifest["migrations"]) - known:
            raise BackupError("This backup comes from a newer version of the application. Update first, then restore.")

        safety = create_backup(actor, BackupJob.Trigger.RESTORE) if _has_tables() else None
        script = Path(temp) / "restore.sql"
        _run(["pg_restore", "--no-owner", "--no-privileges", f"--file={script}", str(folder / "database.dump")])
        connections.close_all()
        _run(["psql", "--no-psqlrc", "--quiet", "--set=ON_ERROR_STOP=1", "--single-transaction",
              "--command=SET lock_timeout = '30s'",
              "--command=DROP SCHEMA public CASCADE", "--command=CREATE SCHEMA public", f"--file={script}"])

        media = Path(settings.MEDIA_ROOT) / "attachments"
        media.mkdir(parents=True, exist_ok=True)
        restored = folder / "attachments"
        names = {p.name for p in restored.iterdir()} if restored.is_dir() else set()
        for name in names:
            incoming = media / f".{name}.incoming"
            shutil.copyfile(restored / name, incoming)
            incoming.chmod(0o640)
            incoming.replace(media / name)
        for old in media.iterdir():
            if old.is_file() and old.name not in names:
                old.unlink()  # still in the safety backup

    call_command("migrate", interactive=False, verbosity=0)
    Session.objects.all().delete()  # nobody stays signed in with an old session
    # In the restored data, the run that made this very backup is still marked as running.
    BackupJob.objects.filter(status="running").update(status="done", filename=path.name, finished_at=timezone.now())
    BackupJob.objects.filter(status="requested").update(status="failed", error="Interrupted")
    record(actor, "backup.restored", note=f"{path.name}; previous state saved as {safety.name if safety else 'nothing'}")
    return safety


def _has_tables():
    return SiteSettings._meta.db_table in connection.introspection.table_names()
