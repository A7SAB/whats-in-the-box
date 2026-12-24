"""Brute-force protection for the sign-in form and for two-step codes."""
import hashlib
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from .models import LoginThrottle

WINDOW = timedelta(minutes=15)
LOCKOUT = timedelta(minutes=15)
# Five tries for one account from one address. The wider limits catch password
# spraying (one address, many accounts) and distributed guessing.
LIMIT_PAIR, LIMIT_ADDRESS, LIMIT_ACCOUNT = 5, 25, 25
LIMIT_CODE = 5


def _key(*parts):
    return hashlib.sha256("|".join(str(p) for p in parts).encode()).hexdigest()


def login_limits(account, ip):
    return [(_key("pair", account, ip), LIMIT_PAIR),
            (_key("ip", ip), LIMIT_ADDRESS),
            (_key("account", account), LIMIT_ACCOUNT)]


def code_limits(user_id):
    return [(_key("code", user_id), LIMIT_CODE)]


@transaction.atomic
def attempt(limits):
    """Count an attempt before checking it, so parallel guesses cannot slip through.

    Returns (seconds to wait or 0, whether this attempt is the one that locked).
    """
    now = timezone.now()
    wait, just_locked = 0, False
    for key, limit in sorted(limits):  # fixed order avoids deadlocks
        LoginThrottle.objects.bulk_create([LoginThrottle(key=key, window_started=now)], ignore_conflicts=True)
        row = LoginThrottle.objects.select_for_update().get(key=key)
        if row.locked_until and row.locked_until > now:
            wait = max(wait, int((row.locked_until - now).total_seconds()) + 1)
            continue
        if row.locked_until or now - row.window_started > WINDOW:
            row.attempts, row.window_started, row.locked_until = 0, now, None
        row.attempts += 1
        if row.attempts > limit:
            row.locked_until = now + LOCKOUT
            wait = max(wait, int(LOCKOUT.total_seconds()))
            just_locked = True
        row.save()
    return wait, just_locked


@transaction.atomic
def clear_after_success(limits):
    """Forget the attempts for this account. The shared per-address counter only
    takes back this one attempt, so one valid account cannot be used to reset it."""
    address_key = limits[1][0] if len(limits) > 1 else None
    for key, _ in sorted(limits):
        row = LoginThrottle.objects.select_for_update().filter(key=key).first()
        if row is None:
            continue
        if key == address_key:
            row.attempts = max(0, row.attempts - 1)
            row.save(update_fields=["attempts"])
        else:
            row.delete()


def purge():
    cutoff = timezone.now() - WINDOW - LOCKOUT
    return LoginThrottle.objects.filter(window_started__lt=cutoff).delete()[0]
