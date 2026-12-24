"""Who is doing something, and from where.

Every service function takes an Actor. That gives the web interface and the
command line one shared path through permission checks and audit logging.
"""
from dataclasses import dataclass
from typing import Any

from django.core.exceptions import PermissionDenied

from accounts.capabilities import REMEMBERED


class PasswordNeeded(PermissionDenied):
    """The person may do this, but this device was remembered: ask for the password first."""


@dataclass(frozen=True)
class Actor:
    name: str
    source: str  # "web", "cli" or "system"
    user: Any = None
    ip: str | None = None
    remembered: bool = False  # signed in by a device cookie, not a password

    @classmethod
    def web(cls, user, ip=None, remembered=False):
        return cls(name=user.username, source="web", user=user, ip=ip, remembered=remembered)

    @classmethod
    def cli(cls):
        # Someone with shell access to the server already controls the database,
        # so the command line acts with full capabilities and is audited as such.
        return cls(name="Command line", source="cli")

    @classmethod
    def system(cls):
        return cls(name="Scheduler", source="system")

    @property
    def unrestricted(self):
        return self.user is None and self.source in {"cli", "system"}

    def can(self, capability):
        """Whether this person holds the capability at all."""
        if self.unrestricted:
            return True
        return bool(self.user and self.user.is_active and self.user.can(capability))

    def require(self, *capabilities):
        """Insist on at least one of these capabilities, and on a typed password if they are sensitive."""
        held = {c for c in capabilities if self.can(c)}
        if not held:
            raise PermissionDenied(f"This action needs the “{capabilities[0]}” permission.")
        if self.remembered and not held & REMEMBERED:
            raise PasswordNeeded
