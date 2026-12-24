import uuid

from django.conf import settings
from django.db import models


class Document(models.Model):
    """A finished PDF, kept for a day so that preview, print and email all use the same file."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    kind = models.CharField(max_length=10, choices=[("report", "Report"), ("labels", "Labels")])
    title = models.CharField(max_length=120)
    pdf = models.BinaryField()
    pages = models.PositiveIntegerField()
    count = models.PositiveIntegerField()  # items or labels in it
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    @property
    def page_numbers(self):
        """The pages shown in the preview."""
        return range(1, min(self.pages, 20) + 1)


class OutgoingEmail(models.Model):
    """An email waiting for the mail container, which is the only one that can reach a mail server."""

    class Status(models.TextChoices):
        WAITING = "waiting", "Waiting"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"

    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    to = models.JSONField()
    reply_to = models.EmailField(blank=True)
    subject = models.CharField(max_length=150)
    body = models.TextField(max_length=4000)
    filename = models.CharField(max_length=140)
    pdf = models.BinaryField(null=True, blank=True)  # emptied once sent
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.WAITING)
    attempts = models.PositiveSmallIntegerField(default=0)
    next_try = models.DateTimeField()
    error = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["status", "next_try"], name="email_queue_idx")]

    def __str__(self):
        return self.subject
