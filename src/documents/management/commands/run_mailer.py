"""Delivers queued emails. Runs in its own container, the only one with a way out."""
import logging
import signal
import smtplib
import time
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.core.mail import EmailMessage, get_connection
from django.core.management.base import BaseCommand
from django.db import close_old_connections, transaction
from django.utils import timezone

from audit.log import record
from core.actor import Actor
from documents.models import OutgoingEmail

log = logging.getLogger("mailer")
HEARTBEAT = Path("/tmp/mailer-heartbeat")  # noqa: S108  # nosec B108 - private tmpfs
WAITS = [1, 5, 15, 60, 240]  # minutes between tries


def deliver_one():
    """Send the next email that is due. Returns False when there is none."""
    with transaction.atomic():
        email = OutgoingEmail.objects.select_for_update(skip_locked=True).filter(
            status="waiting", next_try__lte=timezone.now()).order_by("next_try").first()
        if email is None:
            return False
        email.attempts += 1
        try:
            message = EmailMessage(email.subject, email.body, settings.DEFAULT_FROM_EMAIL, email.to,
                                   reply_to=[email.reply_to] if email.reply_to else None, connection=get_connection())
            message.attach(email.filename, bytes(email.pdf), "application/pdf")
            message.send()
        except (OSError, smtplib.SMTPException) as exc:
            email.error = f"{type(exc).__name__}: {exc}"[:300]
            permanent = isinstance(exc, (smtplib.SMTPRecipientsRefused, smtplib.SMTPAuthenticationError))
            if permanent or email.attempts > len(WAITS):
                email.status, email.pdf = "failed", None
                record(Actor.system(), "report.failed", note=f"{email.subject}: {email.error}")
            else:
                email.next_try = timezone.now() + timedelta(minutes=WAITS[email.attempts - 1])
            log.warning("Email %s not delivered: %s", email.pk, email.error)
        else:
            email.status, email.sent_at, email.error, email.pdf = "sent", timezone.now(), "", None
            record(Actor.system(), "report.sent", note=f"{email.subject} to {', '.join(email.to)}")
            log.info("Email %s delivered", email.pk)
        email.save()
    return True


class Command(BaseCommand):
    help = "Deliver queued emails until stopped."

    def handle(self, *args, **options):
        running = True

        def stop(*_):
            nonlocal running
            running = False

        signal.signal(signal.SIGTERM, stop)
        signal.signal(signal.SIGINT, stop)
        while running:
            try:
                close_old_connections()
                while running and deliver_one():
                    pass
                HEARTBEAT.touch()
            except Exception:
                log.exception("Mailer problem; trying again shortly")
            for _ in range(5):
                if running:
                    time.sleep(1)
