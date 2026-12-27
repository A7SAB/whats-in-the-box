"""Writing to the audit log."""
from django.db import models

from .models import AuditEvent

ACTIONS = {
    "login.success": "Signed in",
    "login.failed": "Failed sign-in",
    "login.blocked": "Sign-in blocked after too many attempts",
    "logout": "Signed out",
    "login.confirmed": "Confirmed password",
    "device.remembered": "Stayed signed in on a device",
    "device.removed": "Signed out a device",
    "device.reused": "Blocked a copied sign-in cookie",
    "password.changed": "Changed own password",
    "2fa.enabled": "Turned on two-step sign-in",
    "2fa.disabled": "Turned off two-step sign-in",
    "2fa.reset": "Reset two-step sign-in",
    "2fa.recovery_used": "Used a recovery code",
    "user.created": "Created user",
    "user.updated": "Changed user",
    "user.activated": "Activated user",
    "user.deactivated": "Deactivated user",
    "user.password_reset": "Reset password",
    "user.permissions": "Changed permissions",
    "role.created": "Created role",
    "role.updated": "Changed role",
    "role.deleted": "Deleted role",
    "category.created": "Created category",
    "category.updated": "Changed category",
    "category.archived": "Archived category",
    "category.restored": "Restored category",
    "category.deleted": "Deleted category",
    "group.created": "Created group",
    "group.updated": "Changed group",
    "group.archived": "Archived group",
    "group.restored": "Restored group",
    "group.deleted": "Deleted group",
    "pack.added": "Added pack",
    "pack.updated": "Updated pack",
    "pack.used": "Added from pack",
    "pack.made": "Made a pack to share",
    "pack.removed": "Removed pack",
    "location.created": "Created location",
    "location.updated": "Changed location",
    "location.archived": "Archived location",
    "location.restored": "Restored location",
    "location.deleted": "Deleted location",
    "product.created": "Added model",
    "product.updated": "Edited model",
    "product.deleted": "Deleted model",
    "product.setup": "Changed settings of a model",
    "version.created": "Added version",
    "version.updated": "Changed version",
    "version.deleted": "Deleted version",
    "template.created": "Created template",
    "template.updated": "Changed template",
    "template.archived": "Archived template",
    "template.restored": "Restored template",
    "template.deleted": "Deleted template",
    "attribute.created": "Created attribute",
    "attribute.updated": "Changed attribute",
    "item.condition": "Changed condition",
    "item.split": "Split into pieces",
    "upgrade.template": "Turned an empty model into a template",
    "upgrade.combined": "Combined under one model",
    "upgrade.rules": "Changed what is asked for",
    "item.created": "Added item",
    "item.updated": "Edited item",
    "item.quantity": "Changed quantity",
    "item.moved": "Moved stock",
    "item.put": "Put in",
    "item.taken": "Took out",
    "item.given": "Gave out",
    "item.passed": "Passed on",
    "item.closed": "Closed a taken-out entry",
    "item.owner": "Changed owner",
    "location.checked": "Checked contents",
    "item.archived": "Archived item",
    "item.restored": "Restored item",
    "item.deleted": "Deleted item",
    "item.lent": "Lent out",
    "item.returned": "Returned",
    "itemtype.created": "Created object type",
    "itemtype.updated": "Changed object type",
    "itemtype.archived": "Archived object type",
    "itemtype.restored": "Restored object type",
    "itemtype.deleted": "Deleted object type",
    "report.created": "Made a report",
    "report.emailed": "Emailed a report",
    "report.sent": "Email delivered",
    "report.failed": "Email failed",
    "labels.created": "Made labels",
    "attachment.added": "Added file",
    "attachment.removed": "Removed file",
    "inventory.exported": "Exported inventory",
    "inventory.imported": "Imported inventory",
    "settings.updated": "Changed settings",
    "backup.requested": "Requested backup",
    "backup.created": "Created backup",
    "backup.failed": "Backup failed",
    "backup.downloaded": "Downloaded backup",
    "backup.inventory": "Downloaded inventory backup",
    "backup.config": "Downloaded configuration backup",
    "backup.restore_requested": "Confirmed a restore",
    "backup.restore_failed": "Restore failed",
    "backup.inventory_restored": "Restored the inventory",
    "backup.config_restored": "Restored the configuration",
    "backup.restored": "Restored backup",
}


def _short(text, most=300):
    """The label of an entry is only a reminder, so a long one ends in “…”."""
    return text if len(text) <= most else f"{text[:most - 1]}…"


def record(actor, action, obj=None, changes=None, note=""):
    """Append one event. Call inside the same transaction as the change itself."""
    if action not in ACTIONS:
        raise ValueError(f"Unknown audit action: {action}")
    return AuditEvent.objects.create(
        actor=actor.user, actor_name=actor.name, source=actor.source, ip=actor.ip, action=action,
        object_type=obj._meta.model_name if obj is not None else "",
        object_id=obj.pk if obj is not None else None,
        object_label=_short(str(obj)) if obj is not None else "",
        changes=changes or {}, note=_short(note),
    )


def plain(value):
    if isinstance(value, models.Model):
        return str(value)
    if value is None or isinstance(value, (str, int, float, bool, list)):
        return value
    return str(value)


def snapshot(obj, fields):
    return {name: plain(getattr(obj, name)) for name in fields}


def diff(before, after):
    return {name: [before.get(name), after.get(name)]
            for name in {**before, **after} if before.get(name) != after.get(name)}
