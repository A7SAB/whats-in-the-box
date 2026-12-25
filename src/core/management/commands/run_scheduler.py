"""A small loop that runs backups and housekeeping. Runs in its own container."""
import json
import logging
import shutil
import signal
import time
from datetime import timedelta
from pathlib import Path

from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import close_old_connections
from django.utils import timezone

from accounts import twofactor
from accounts.models import User
from accounts.throttle import purge
from audit.log import record
from core import archives, backups
from core.actor import Actor
from core.models import BackupJob, RestoreJob, SiteSettings
from documents.services import purge as purge_documents

log = logging.getLogger("scheduler")
HEARTBEAT = Path("/tmp/scheduler-heartbeat")  # noqa: S108  # nosec B108 - private tmpfs


def backup_due(site, now):
    """True once per day after the chosen hour. A failed run is retried after 30 minutes."""
    if not site.backup_enabled:
        return False
    slot = now.replace(hour=site.backup_hour, minute=0, second=0, microsecond=0)
    if slot > now:
        slot -= timedelta(days=1)
    runs = BackupJob.objects.filter(trigger=BackupJob.Trigger.SCHEDULE, requested_at__gte=slot)
    if runs.filter(status=BackupJob.Status.DONE).exists():
        return False
    return not runs.filter(requested_at__gt=now - timedelta(minutes=30)).exists()


def tick(now=None):
    actor = Actor.system()
    for job in BackupJob.objects.filter(status=BackupJob.Status.REQUESTED).order_by("requested_at"):
        # Credit the person who pressed the button.
        by = Actor(name=job.requested_by.username, source="web", user=job.requested_by) if job.requested_by else actor
        _attempt(backups.run_job, job, by)
    for job in RestoreJob.objects.filter(status=RestoreJob.Status.REQUESTED).order_by("created_at"):
        if job.kind == "full":
            restore_everything(job)
            return  # the other jobs were in the database that is gone
        restore_part(job)
    if backup_due(SiteSettings.load(), now or timezone.localtime()):
        _attempt(backups.create_backup, actor, BackupJob.Trigger.SCHEDULE)


def restore_part(job):
    """Restore an uploaded inventory or configuration, after saving everything as it is now."""
    by = Actor(name=job.requested_by.username, source="web", user=job.requested_by)
    job.status = RestoreJob.Status.RUNNING
    job.save()
    upload = archives.incoming() / job.upload if job.upload else None
    try:
        job.safety = backups.create_backup(by, BackupJob.Trigger.RESTORE).name
        if job.kind == archives.INVENTORY:
            archives.restore_inventory(by, upload)
        else:
            archives.restore_config(by, json.loads(twofactor.decrypt(job.payload)))
        job.status = RestoreJob.Status.DONE
        log.info("Restored %s", job)
    except (ValidationError, PermissionDenied, backups.BackupError, OSError) as exc:
        job.status = RestoreJob.Status.FAILED
        job.error = " ".join(exc.messages) if isinstance(exc, ValidationError) else str(exc)
        record(by, "backup.restore_failed", note=job.error)
        log.error("Restore failed: %s", job.error)
    finally:
        job.finished_at, job.payload, job.upload = timezone.now(), "", ""
        job.save()
        if upload:
            upload.unlink(missing_ok=True)


def restore_everything(job):
    """Restore an uploaded full backup. It also replaces the table that this job is in."""
    by = Actor(name=job.requested_by.username, source="web", user=job.requested_by)
    upload, name = archives.incoming() / job.upload, json.loads(job.payload)["name"]
    job.status = RestoreJob.Status.RUNNING
    job.save()
    done = {"kind": job.kind, "summary": job.summary, "made_at": job.made_at, "status": RestoreJob.Status.DONE}
    try:
        with backups.closed():
            safety = backups.restore(by, upload, uploaded_as=name)
        log.info("Restored everything from an uploaded backup")
        person = User.objects.filter(username__iexact=by.name).first()
        if person:  # otherwise only the audit log tells
            RestoreJob.objects.create(**done, requested_by=person, finished_at=timezone.now(), safety=safety.name)
    except (PermissionDenied, backups.BackupError, OSError) as exc:
        job.status, job.error, job.finished_at = RestoreJob.Status.FAILED, str(exc), timezone.now()
        job.payload = job.upload = ""
        job.save()
        record(by, "backup.restore_failed", note=job.error)
        log.error("Restore failed: %s", job.error)
    finally:
        upload.unlink(missing_ok=True)


def tidy_restores():
    """Forget uploads nobody confirmed, and files left behind by an interruption."""
    old = timezone.now() - timedelta(hours=6)
    RestoreJob.objects.filter(status=RestoreJob.Status.CHECKED, created_at__lt=old).delete()
    for path in archives.incoming().iterdir():
        if path.stat().st_mtime < old.timestamp():
            if path.is_dir():
                shutil.rmtree(path, ignore_errors=True)
            else:
                path.unlink(missing_ok=True)


def _attempt(function, *args):
    try:
        log.info("Backup written: %s", function(*args).name)
    except backups.BackupError as exc:
        log.error("Backup failed: %s", exc)


class Command(BaseCommand):
    help = "Run scheduled backups and housekeeping until stopped."

    def handle(self, *args, **options):
        running = True

        def stop(*_):
            nonlocal running
            running = False

        signal.signal(signal.SIGTERM, stop)
        signal.signal(signal.SIGINT, stop)
        backups.reopen()
        BackupJob.objects.filter(status=BackupJob.Status.RUNNING).update(
            status=BackupJob.Status.FAILED, error="Interrupted by a restart")
        RestoreJob.objects.filter(status=RestoreJob.Status.RUNNING).update(
            status=RestoreJob.Status.FAILED, error="Interrupted by a restart. Nothing was changed.", payload="")
        housekeeping = 0.0
        while running:
            try:
                close_old_connections()
                tick()
                if time.monotonic() - housekeeping > 3600 or not housekeeping:
                    call_command("clearsessions")
                    purge()
                    purge_documents()
                    tidy_restores()
                    housekeeping = time.monotonic()
                HEARTBEAT.touch()
            except Exception:
                log.exception("Scheduler problem; trying again shortly")
            for _ in range(10):
                if running:
                    time.sleep(1)
