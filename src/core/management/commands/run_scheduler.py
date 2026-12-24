"""A small loop that runs backups and housekeeping. Runs in its own container."""
import logging
import signal
import time
from datetime import timedelta
from pathlib import Path

from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import close_old_connections
from django.utils import timezone

from accounts.throttle import purge
from core import backups
from core.actor import Actor
from core.models import BackupJob, SiteSettings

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
    if backup_due(SiteSettings.load(), now or timezone.localtime()):
        _attempt(backups.create_backup, actor, BackupJob.Trigger.SCHEDULE)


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
        BackupJob.objects.filter(status=BackupJob.Status.RUNNING).update(
            status=BackupJob.Status.FAILED, error="Interrupted by a restart")
        housekeeping = 0.0
        while running:
            try:
                close_old_connections()
                tick()
                if time.monotonic() - housekeeping > 3600 or not housekeeping:
                    call_command("clearsessions")
                    purge()
                    housekeeping = time.monotonic()
                HEARTBEAT.touch()
            except Exception:
                log.exception("Scheduler problem; trying again shortly")
            for _ in range(10):
                if running:
                    time.sleep(1)
