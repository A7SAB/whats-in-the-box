"""Session lifetime, remembered devices, forced password changes and mandatory two-step sign-in."""
import time

from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.models import AnonymousUser
from django.shortcuts import redirect
from django.urls import reverse

from audit.log import record
from core.actor import Actor
from core.models import SiteSettings

from . import devices


class DeviceMiddleware:
    """Ends stale sessions, and quietly starts a limited one on a remembered device.

    Runs straight after authentication, before the sign-in requirement is checked.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        token = None
        if request.user.is_authenticated and self._stale(request):
            request.session.flush()
            request.user = AnonymousUser()
            request.session_expired = True
        if not request.user.is_authenticated and devices.COOKIE in request.COOKIES and request.path not in self._skip():
            found = devices.recognise(request)
            if found:
                user, device, token = found
                user.backend = settings.AUTHENTICATION_BACKENDS[0]
                form_token = request.META.get("CSRF_COOKIE")
                login(request, user)
                if form_token:
                    # login() swaps the form token. Same browser, same person: keep it, so that a
                    # page left open for an hour can still be used without reloading.
                    request.META["CSRF_COOKIE"] = form_token
                    request.META.pop("CSRF_COOKIE_NEEDS_UPDATE", None)
                request.session["started"] = request.session["seen"] = int(time.time())
                request.session["remembered"] = True
                record(Actor.web(user, request.client_ip, remembered=True), "login.success", user,
                       note=f"Remembered device: {device.label}")
        response = self.get_response(request)
        if token:
            devices.set_cookie(response, device, token)
        return response

    @staticmethod
    def _skip():
        return {reverse("logout"), reverse("healthz")}

    @staticmethod
    def _stale(request):
        now = int(time.time())
        idle = now - request.session.get("seen", 0)
        if (now - request.session.get("started", 0) > settings.SESSION_ABSOLUTE_HOURS * 3600
                or idle > SiteSettings.load().session_idle_minutes * 60):
            return True
        if idle > 30:  # avoid a write on every request
            request.session["seen"] = now
        return False


class AccountPolicyMiddleware:
    """Temporary passwords must be replaced, and two-step sign-in set up where required."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return (request.user.is_authenticated and self._enforce(request)) or self.get_response(request)

    def _enforce(self, request):
        if request.path in {reverse("logout"), reverse("password_change"), reverse("confirm")}:
            return None
        if request.user.must_change_password:
            return redirect("password_change")
        if (SiteSettings.load().require_admin_2fa and request.user.has_administrative_access
                and not request.user.totp_enabled and request.path != reverse("two_factor")):
            return redirect("two_factor")
        return None
