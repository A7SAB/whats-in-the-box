"""Staying signed in on a phone, so that scanning a box doesn't mean typing a password.

A remembered device gives a session limited to capabilities.REMEMBERED (search,
put, take, check). Anything beyond that asks for the password again; see
core.actor.Actor.require.
"""
import hashlib
import re
import secrets
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare

from audit.log import record
from core.actor import Actor
from core.models import SiteSettings

from .models import Device

COOKIE = "__Host-device" if settings.SECURE_COOKIES else "device"
# Two pages opened at once both present the old token; allow that briefly.
GRACE = timedelta(seconds=60)
MAX_PER_USER = 10


def _hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def describe(agent):
    """A short name such as “iPhone, Safari”, for the list of devices."""
    system = next((name for pattern, name in [
        ("iPhone", "iPhone"), ("iPad", "iPad"), ("Android", "Android"), ("Windows", "Windows"),
        ("Macintosh", "Mac"), ("CrOS", "Chromebook"), ("Linux", "Linux")] if pattern in agent), "Unknown device")
    browser = next((name for pattern, name in [
        (r"Edg", "Edge"), (r"SamsungBrowser", "Samsung Internet"), (r"OPR/", "Opera"), (r"Firefox|FxiOS", "Firefox"),
        (r"Chrome|CriOS", "Chrome"), (r"Safari", "Safari")] if re.search(pattern, agent)), "")
    return f"{system}, {browser}" if browser else system


def set_cookie(response, device, token):
    response.set_cookie(COOKIE, f"{device.pk}:{token}", expires=device.expires_at, path="/",
                        secure=settings.SECURE_COOKIES, httponly=True, samesite="Lax")


def remember(request, user):
    """Create a device for someone who just proved who they are. Returns (device, token) or None."""
    days = SiteSettings.load().remember_days
    if not days:
        return None
    token, now = secrets.token_urlsafe(32), timezone.now()
    forget(request)
    device = Device.objects.create(user=user, label=describe(request.META.get("HTTP_USER_AGENT", "")),
                                   digest=_hash(token), rotated_at=now, expires_at=now + timedelta(days=days))
    for old in user.devices.all()[MAX_PER_USER:]:
        old.delete()
    record(Actor.web(user, request.client_ip), "device.remembered", user, note=device.label)
    return device, token


def _lookup(request):
    device_id, _, token = request.COOKIES.get(COOKIE, "").partition(":")
    if not (device_id.isascii() and device_id.isdigit() and len(device_id) < 18 and token):
        return None, ""
    device = Device.objects.select_for_update(of=("self",)).select_related("user__role").filter(pk=device_id).first()
    return device, _hash(token)


@transaction.atomic
def recognise(request):
    """Return (user, device, new token) for a valid device cookie, else None."""
    device, digest = _lookup(request)
    if device is None:
        return None
    now, user = timezone.now(), device.user
    days = SiteSettings.load().remember_days
    if not days or device.expires_at <= now or not user.is_active or device.created_at + timedelta(days=days) <= now:
        device.delete()
        return None
    if constant_time_compare(digest, device.digest):
        token = secrets.token_urlsafe(32)
        device.previous_digest, device.digest, device.rotated_at = device.digest, _hash(token), now
        device.save(update_fields=["previous_digest", "digest", "rotated_at"])
        return user, device, token
    if constant_time_compare(digest, device.previous_digest):
        if now - device.rotated_at <= GRACE:
            return user, device, None  # the other page already got the new token
        # An old token came back: the cookie exists in two places. Trust neither.
        record(Actor(name=user.username, source="web", ip=request.client_ip), "device.reused", user, note=device.label)
        device.delete()
    return None


@transaction.atomic
def forget(request):
    device, digest = _lookup(request)
    if device is not None and digest in (device.digest, device.previous_digest):
        device.delete()
