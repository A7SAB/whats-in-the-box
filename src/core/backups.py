"""Backing up and restoring the database together with uploaded files.

A backup is one .tar file holding a PostgreSQL dump, every attachment and a
manifest with checksums. A .sha256 file sits beside it so offline copies can be
checked with standard tools.
"""
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess  # nosec B404 - fixed commands, no shell
import tarfile
import tempfile
import time
from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime, timedelta
from pathlib import Path

from django.conf import settings
from django.contrib.sessions.models import Session
from django.core.management import call_command
from django.db import connection, connections
from django.db.migrations.loader import MigrationLoader
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from accounts.models import User
from audit.log import record

from .models import BackupJob, RestoreJob, SiteSettings

NAME = re.compile(r"^inventory-(\d{8}-\d{6})(?:-\d+)?\.tar$")
FORMAT = 1
LOCK_ID = 724_501
CLOSED_AT_MOST = 2 * 3600  # seconds; a forgotten notice must not lock everyone out for good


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
            if sum(member.size for member in tar) > Path(path).stat().st_size:
                raise BackupError("This file is not a valid backup, or it is damaged.")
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
    except (tarfile.TarError, OSError, KeyError, ValueError, TypeError, AttributeError) as exc:
        raise BackupError("This file is not a valid backup, or it is damaged.") from exc
    return manifest


def _check_version(manifest):
    known = {".".join(key) for key in MigrationLoader(connection).disk_migrations}
    if set(manifest["migrations"]) - known:
        raise BackupError("This backup comes from a newer version of the application. Update first, then restore.")


def verify(path):
    with tempfile.TemporaryDirectory(dir=root()) as folder:
        manifest = _unpack(Path(path), Path(folder))
        _run(["pg_restore", "--list", str(Path(folder) / "database.dump")])
    return manifest


def _rows(folder, table):
    """The rows of one table inside an unpacked backup, as dictionaries of text."""
    script = folder / f"{table}.sql"
    _run(["pg_restore", "--data-only", f"--table={table}", f"--file={script}", str(folder / "database.dump")])
    columns = None
    with script.open(encoding="utf-8", errors="replace", newline="\n") as lines:
        for line in lines:
            line = line.rstrip("\n")
            if columns is None:
                if match := re.match(rf"COPY public\.{table} \((.+)\) FROM stdin;", line):
                    columns = [name.strip('" ') for name in match[1].split(",")]
            elif line == "\\.":
                break
            else:
                yield dict(zip(columns, line.split("\t"), strict=False))
    script.unlink()


def inspect(path, folder, username):
    """Check an uploaded backup completely, without changing anything, and say what is in it.

    The web container calls this, and can't write to the backups folder: `folder` is where it may work.
    """
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        temp = Path(temp)
        manifest = _unpack(Path(path), temp)
        try:
            _check_version(manifest)
            made = parse_datetime(manifest["created"])
            version = str(manifest["app_version"])[:20]
        except (KeyError, ValueError, TypeError) as exc:
            raise BackupError("This file is not a valid backup, or it is damaged.") from exc
        if made is None or timezone.is_naive(made):
            raise BackupError("This file is not a valid backup, or it is damaged.")
        items = sum(1 for _ in _rows(temp, "inventory_item"))
        users = list(_rows(temp, "accounts_user"))
    files = len(manifest["files"]) - 1

    def many(count, one):
        return f"{count:,} {one}{'' if count == 1 else 's'}"

    return {"made": made, "summary": f"{many(items, 'item')}, {many(len(users), 'user')} and {many(files, 'file')}, "
                                     f"saved by version {version}",
            "has_account": any(u.get("username", "").lower() == username.lower() and u.get("is_active") == "t"
                               for u in users)}


# --- Closed while everything is replaced --------------------------------------

def _notice():
    return Path(settings.MEDIA_ROOT) / "incoming" / "restoring"


@contextmanager
def closed():
    """Keep people out of the website meanwhile. What they enter would be lost."""
    notice = _notice()
    notice.parent.mkdir(parents=True, exist_ok=True)
    notice.touch()
    try:
        yield
    finally:
        notice.unlink(missing_ok=True)


def is_closed():
    try:
        return time.time() - _notice().stat().st_mtime < CLOSED_AT_MOST
    except OSError:
        return False


def reopen():
    """After a restart in the middle of a restore: finish the last step, and let people in again."""
    if _notice().exists():
        call_command("migrate", interactive=False, verbosity=0)
        _notice().unlink(missing_ok=True)


# --- Restoring ----------------------------------------------------------------

def _replace_database(folder, uploaded):
    """In one transaction: if anything goes wrong, the database is left exactly as it was."""
    script = folder.parent / "restore.sql"
    command = ["pg_restore", "--no-owner", "--no-privileges", f"--file={script}"]
    if uploaded:
        # psql can also start programs. With a key that the file can't know, it refuses every such command,
        # so a file that somebody tampered with can't reach further than the database. Older tools don't
        # have this option, and then the restore stops here.
        command.append(f"--restrict-key={secrets.token_hex(32)}")
    _run([*command, str(folder / "database.dump")])
    connections.close_all()
    _run(["psql", "--no-psqlrc", "--quiet", "--set=ON_ERROR_STOP=1", "--single-transaction",
          "--command=SET lock_timeout = '30s'",
          "--command=DROP SCHEMA public CASCADE", "--command=CREATE SCHEMA public", f"--file={script}"])


def _attachments():
    media = Path(settings.MEDIA_ROOT) / "attachments"
    media.mkdir(parents=True, exist_ok=True)
    return media


def _copy_files(folder):
    """Put the files from an unpacked backup next to the present ones. Returns their names."""
    media, saved = _attachments(), folder / "attachments"
    names = {p.name for p in saved.iterdir()} if saved.is_dir() else set()
    for name in names:
        incoming = media / f".{name}.incoming"
        shutil.copyfile(saved / name, incoming)
        incoming.chmod(0o640)
        incoming.replace(media / name)
    return names


def _keep_only(names):
    for path in _attachments().iterdir():
        if path.is_file() and path.name not in names:
            path.unlink()  # still in the safety backup


def _put_back(safety):
    """Return to the backup that was made just before."""
    with tempfile.TemporaryDirectory(dir=root()) as temp:
        folder = Path(temp) / "unpacked"
        folder.mkdir()
        _unpack(safety, folder)
        names = _copy_files(folder)
        _replace_database(folder, uploaded=False)
        _keep_only(names)


def restore(actor, path, uploaded_as=None):
    """Replace the database and attachments with a backup.

    A safety backup is always made first. If anything goes wrong, before or after
    the database has changed over, everything is as it was.

    `uploaded_as` is the original name of a file that came in through the browser.
    """
    actor.require("backups.manage")
    path = Path(path)
    name = path.name if uploaded_as is None else uploaded_as
    with tempfile.TemporaryDirectory(dir=root()) as temp:
        folder = Path(temp) / "unpacked"
        folder.mkdir()
        _check_version(_unpack(path, folder))
        safety = create_backup(actor, BackupJob.Trigger.RESTORE) if _has_tables() else None
        before = {p.name for p in _attachments().iterdir() if p.is_file()}
        try:
            names = _copy_files(folder)
            _replace_database(folder, uploaded=uploaded_as is not None)
        except (BackupError, OSError):
            _keep_only(before)
            raise
        try:
            call_command("migrate", interactive=False, verbosity=0)
            _after_restore(name)
        except Exception as exc:
            if safety is None:
                raise
            _put_back(safety)
            raise BackupError("This backup could not be brought to the present version, so everything was put back "
                              f"as it was ({type(exc).__name__}).") from exc
        _keep_only(names)
    if actor.user:  # the same person can have another number in the backup, or not be in it
        actor = replace(actor, user=User.objects.filter(username__iexact=actor.name).first())
    record(actor, "backup.restored", note=f"{name}; previous state saved as {safety.name if safety else 'nothing'}")
    return safety


def _after_restore(name):
    """Nothing that was under way when the backup was made may start again now."""
    from documents.models import OutgoingEmail

    Session.objects.all().delete()  # nobody stays signed in with an old session
    # In the restored data, the run that made this very backup is still marked as running.
    BackupJob.objects.filter(status="running").update(status="done", filename=name[:120], finished_at=timezone.now())
    BackupJob.objects.filter(status="requested").update(status="failed", error="Interrupted")
    RestoreJob.objects.filter(status="checked").delete()
    RestoreJob.objects.filter(status__in=["requested", "running"]).update(
        status="failed", error="Not finished when this backup was made.", payload="", upload="")
    OutgoingEmail.objects.filter(status="waiting").update(
        status="failed", pdf=None, error="Not sent, because a backup was restored.")


def _has_tables():
    return SiteSettings._meta.db_table in connection.introspection.table_names()
