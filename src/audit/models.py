from django.conf import settings
from django.db import models


class AuditEvent(models.Model):
    """An append-only record of something that happened.

    A database trigger (see migration 0002) rejects UPDATE, DELETE and TRUNCATE,
    so entries cannot be changed through the application, the command line or
    an ordinary SQL statement.
    """

    at = models.DateTimeField(auto_now_add=True, db_index=True)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT, related_name="+")
    actor_name = models.CharField(max_length=150)  # as it was at the time
    source = models.CharField(max_length=10, choices=[("web", "Browser"), ("cli", "Command line"), ("system", "System")])
    ip = models.GenericIPAddressField(null=True)
    action = models.CharField(max_length=40, db_index=True)
    object_type = models.CharField(max_length=30, blank=True)
    object_id = models.BigIntegerField(null=True)
    object_label = models.CharField(max_length=300, blank=True)
    changes = models.JSONField(default=dict)  # {"field": [before, after]}
    note = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ["-at", "-id"]
        indexes = [models.Index(fields=["object_type", "object_id", "-at"], name="audit_object_idx")]

    def __str__(self):
        return f"{self.at:%Y-%m-%d %H:%M} {self.actor_name} {self.action}"

    @property
    def action_label(self):
        from .log import ACTIONS

        return ACTIONS.get(self.action, self.action)

    @property
    def icon(self):
        """The icon of its section, or a plain one for an action that this version doesn't know."""
        from .sections import ICONS, section_of

        return ICONS.get(section_of(self.action), "history")

    @property
    def deltas(self):
        """[(name, before, after)], for the pages.

        A template can't use `changes.items`: Django looks for a key called "items" first, and deleting a group
        writes one. Entries can't be corrected afterwards, so a value that isn't a pair is shown as it is.
        A field that was empty and still is, such as the description of something deleted, says nothing.
        """
        changes = self.changes if isinstance(self.changes, dict) else {"changes": self.changes}
        rows = [(name, *value) if isinstance(value, (list, tuple)) and len(value) == 2 else (name, None, value)
                for name, value in changes.items()]
        return [row for row in rows if row[1] not in (None, "") or row[2] not in (None, "")]
