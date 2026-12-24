from datetime import datetime, time

from django.db.models import Q
from django.shortcuts import render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_safe

from core.web import needs, paginate

from .log import ACTIONS
from .models import AuditEvent

AREAS = [("login", "Signing in"), ("user", "Users"), ("role", "Roles"), ("device", "Devices"),
         ("item", "Items"), ("product", "Models"), ("category", "Categories"), ("itemtype", "Object types (before 1.4)"),
         ("upgrade", "Changes made by an update"),
         ("report", "Reports"), ("labels", "Labels"),
         ("group", "Groups"), ("location", "Locations"), ("attachment", "Files"), ("inventory", "Import and export"),
         ("settings", "Settings"), ("backup", "Backups"), ("2fa", "Two-step sign-in"), ("password", "Password changes")]


def _day(value, end=False):
    try:
        day = parse_date(value or "")
    except ValueError:
        return None
    return timezone.make_aware(datetime.combine(day, time.max if end else time.min)) if day else None


@needs("audit.view")
@require_safe
def audit(request):
    events = AuditEvent.objects.select_related("actor")
    text = request.GET.get("q", "").strip()
    area = request.GET.get("area", "")
    if text:
        events = events.filter(Q(actor_name__icontains=text) | Q(object_label__icontains=text)
                               | Q(note__icontains=text))
    if area in dict(AREAS):
        events = events.filter(action__in=[a for a in ACTIONS if a.split(".")[0] == area
                                           or (area == "login" and a == "logout")])
    if start := _day(request.GET.get("from")):
        events = events.filter(at__gte=start)
    if end := _day(request.GET.get("to"), end=True):
        events = events.filter(at__lte=end)
    return render(request, "manage/audit.html", {
        "section": "audit", "page": paginate(request, events, 50), "areas": AREAS, "area": area, "q": text})
