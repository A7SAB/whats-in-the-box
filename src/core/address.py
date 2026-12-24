"""The names and addresses this server answers to.

SITE_HOST in .env always works, so a mistake in the settings can't lock anyone out.
Administrators choose the main address, and others that also work, in the browser.
"""
import ipaddress
import re

from django.conf import settings
from django.core.exceptions import ValidationError

LABEL = re.compile(r"(?!-)[a-z0-9-]{1,63}(?<!-)\Z")


def clean_host(text):
    """“https://Inventory.example.com/” becomes “inventory.example.com”."""
    host = re.sub(r"^[a-z]+://", "", (text or "").strip().lower()).split("/")[0].rstrip(".")
    if not host:
        return ""
    if host.count(":") == 1:
        raise ValidationError("Leave out the port. It is HTTPS_PORT in the file .env.")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        if address.version == 6:
            raise ValidationError("Use a name or an IPv4 address, such as 192.168.1.20.")
        return host
    labels = host.split(".")
    if len(host) > 253 or not all(LABEL.match(part) for part in labels) or labels[-1].isdigit():
        raise ValidationError(f"“{host}” isn't a name or IP address. Use letters, digits, dots and dashes, "
                              "for example inventory.example.com.")
    return host


def split_hosts(text):
    return [part for part in re.split(r"[\s,;]+", text or "") if part]


def is_ip(host):
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return False
    return True


def main_host():
    from .models import SiteSettings

    return SiteSettings.load().address or settings.SITE_HOST


def known_hosts():
    from .models import SiteSettings

    site = SiteSettings.load()
    return {settings.SITE_HOST.lower(), *settings.EXTRA_HOSTS, *filter(None, [site.address]),
            *split_hosts(site.other_addresses)}


def url_for(host):
    return f"https://{host}" + ("" if settings.HTTPS_PORT == "443" else f":{settings.HTTPS_PORT}")


def public_url():
    """The address on QR labels."""
    return url_for(main_host())
