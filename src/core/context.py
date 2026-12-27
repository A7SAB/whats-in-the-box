from django.conf import settings

from .appearance import resolve
from .models import SiteSettings


def site(request):
    settings_row = SiteSettings.load()
    user = getattr(request, "user", None)
    return {
        "site": settings_row,
        "upload_mb": settings.MAX_UPLOAD_MB,
        "look": resolve(user, settings_row),
        "caps": user.capabilities if user is not None and user.is_authenticated else frozenset(),
    }
