from urllib.parse import urlencode

from django.conf import settings
from django.http import HttpResponse, HttpResponseBadRequest, HttpResponseRedirect
from django.http.request import split_domain_port
from django.shortcuts import redirect
from django.urls import reverse

from . import address, backups
from .actor import Actor, PasswordNeeded

CSP = "; ".join([
    "default-src 'none'",
    "script-src 'self'",
    "style-src 'self'",
    "img-src 'self' data:",
    "font-src 'self'",
    "connect-src 'self'",
    "form-action 'self'",
    "base-uri 'none'",
    "frame-ancestors 'none'",
])


OWN_CHECKS = ("/healthz", "/address-ok")  # asked by the containers themselves, over plain HTTP


class ClosedMiddleware:
    """While a full backup is restored, there may be no tables to ask, and new entries would be lost."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path == "/healthz" or not backups.is_closed():
            return self.get_response(request)
        return HttpResponse(
            '<!doctype html><html lang="en"><meta name="viewport" content="width=device-width">'
            "<title>A backup is being restored</title><h1>A backup is being restored</h1>"
            "<p>This page tries again by itself. Afterwards, everybody signs in again.</p></html>",
            status=503, headers={"Refresh": "10", "Retry-After": "10", "Cache-Control": "no-store",
                                 "Content-Security-Policy": CSP})


class HostMiddleware:
    """Only answer to our own names. Anyone who arrives by another one, or without HTTPS, is sent on."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if settings.DEBUG or request.path in OWN_CHECKS:
            return self.get_response(request)
        host = split_domain_port(request.META.get("HTTP_HOST") or request.META["SERVER_NAME"])[0]
        known = host in address.known_hosts()
        if known and (request.is_secure() or not settings.SECURE_SSL_REDIRECT):
            return self.get_response(request)
        if request.method not in ("GET", "HEAD"):
            return HttpResponseBadRequest("Unknown address", content_type="text/plain")
        # Not permanent: browsers would remember it after the address changes.
        return HttpResponseRedirect((address.url_for(host) if known else address.public_url()) + request.get_full_path())


class SecurityHeadersMiddleware:
    """Strict content security policy: no inline script, no inline style, no third parties."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.headers.setdefault("Content-Security-Policy", CSP)
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=(), usb=()")
        response.headers.setdefault("Cross-Origin-Resource-Policy", "same-origin")
        if not request.path.startswith("/static/"):
            # Inventory pages must not linger in shared caches or after sign-out.
            response.headers.setdefault("Cache-Control", "no-store")
        return response


def client_ip(request):
    """The address the reverse proxy saw.

    Only the right-most X-Forwarded-For entry is used, because our own proxy
    appended it. Anything further left could have been typed by the client.
    """
    if settings.TRUST_PROXY_HEADERS:
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
        if forwarded:
            return _valid_ip(forwarded.split(",")[-1].strip())
    return _valid_ip(request.META.get("REMOTE_ADDR", ""))


def _valid_ip(value):
    import ipaddress

    try:
        return str(ipaddress.ip_address(value))
    except ValueError:
        return None


class ClientAddressMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if "%00" in request.META.get("QUERY_STRING", ""):
            # PostgreSQL text can't hold null bytes, and no browser sends them by accident.
            return HttpResponseBadRequest("Bad request", content_type="text/plain")
        request.client_ip = client_ip(request)
        return self.get_response(request)


class ActorMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.actor = (
            Actor.web(request.user, request.client_ip, remembered=bool(request.session.get("remembered")))
            if request.user.is_authenticated else None)
        return self.get_response(request)

    def process_exception(self, request, exception):
        if not isinstance(exception, PasswordNeeded):
            return None
        # A form can't be replayed after the password page, so return to where it was sent from.
        target = request.get_full_path() if request.method == "GET" else request.META.get("HTTP_REFERER", "")
        return redirect(f"{reverse('confirm')}?{urlencode({'next': target})}")
