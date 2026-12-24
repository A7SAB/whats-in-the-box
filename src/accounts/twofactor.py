"""TOTP two-step sign-in, working entirely offline."""
import base64
import hashlib
import hmac
import secrets
import time

import pyotp
import segno
from cryptography.fernet import Fernet
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import salted_hmac

from audit.log import record

from .models import RecoveryCode, User

ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # no 0/O or 1/I


def _cipher():
    digest = hashlib.sha256(b"inventory-totp:" + settings.FIELD_ENCRYPTION_KEY.encode()).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def encrypt(value):
    return _cipher().encrypt(value.encode()).decode()


def decrypt(value):
    return _cipher().decrypt(value.encode()).decode()


def new_secret():
    return pyotp.random_base32()


def qr_svg(user, secret, issuer):
    uri = pyotp.TOTP(secret).provisioning_uri(name=user.username, issuer_name=issuer)
    # Black on white whatever the theme: scanners need the contrast.
    return segno.make(uri, error="m").svg_inline(scale=5, border=3, dark="#000", light="#fff", omitsize=True)


def _matching_step(secret, code):
    code = "".join(ch for ch in code if ch.isdigit())
    if len(code) != 6:
        return None
    now = int(time.time()) // 30
    for step in (now, now - 1, now + 1):
        if hmac.compare_digest(pyotp.TOTP(secret).at(step * 30), code):
            return step
    return None


def _digest(code):
    normalised = "".join(ch for ch in code.upper() if ch in ALPHABET)
    return salted_hmac("recovery-code", normalised, algorithm="sha256").hexdigest()


@transaction.atomic
def enable(actor, user, secret, code):
    """Turn on two-step sign-in if the code proves the app is set up. Returns recovery codes."""
    step = _matching_step(secret, code)
    if step is None:
        return None
    user.totp_secret, user.totp_enabled, user.totp_last_step = encrypt(secret), True, step
    user.save(update_fields=["totp_secret", "totp_enabled", "totp_last_step"])
    codes = _replace_recovery_codes(user)
    record(actor, "2fa.enabled", user)
    return codes


def _replace_recovery_codes(user):
    user.recovery_codes.all().delete()
    codes = ["-".join("".join(secrets.choice(ALPHABET) for _ in range(5)) for _ in range(2)) for _ in range(10)]
    RecoveryCode.objects.bulk_create([RecoveryCode(user=user, digest=_digest(c)) for c in codes])
    return codes


@transaction.atomic
def disable(actor, user, action="2fa.disabled"):
    user.totp_secret, user.totp_enabled, user.totp_last_step = "", False, 0
    user.save(update_fields=["totp_secret", "totp_enabled", "totp_last_step"])
    user.recovery_codes.all().delete()
    record(actor, action, user)


@transaction.atomic
def verify(actor, user, code):
    """Check a TOTP or recovery code. Each one works once."""
    locked = User.objects.select_for_update().get(pk=user.pk)
    if not locked.totp_enabled:
        return False
    step = _matching_step(decrypt(locked.totp_secret), code)
    if step is not None:
        if step <= locked.totp_last_step:
            return False  # already used
        locked.totp_last_step = step
        locked.save(update_fields=["totp_last_step"])
        return True
    used = locked.recovery_codes.filter(digest=_digest(code), used_at=None).update(used_at=timezone.now())
    if used:
        left = locked.recovery_codes.filter(used_at=None).count()
        record(actor, "2fa.recovery_used", locked, note=f"{left} recovery codes left")
    return bool(used)
