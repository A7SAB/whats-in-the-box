from datetime import datetime, time, timedelta
from itertools import groupby

from django.db.models import Count, Q
from django.shortcuts import render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_safe

from accounts.models import User
from core.web import needs, paginate

from .models import AuditEvent
from .sections import SECTION_OF, SECTIONS, actions_in, section_of

SERVER = "server"  # chosen instead of a person: the command line, updates and work by itself


def _day(value, end=False):
    try:
        day = parse_date(value or "")
    except ValueError:
        return None
    return timezone.make_aware(datetime.combine(day, time.max if end else time.min)) if day else None


def _by_day(events):
    """[(day, "Today", "Yesterday" or nothing, its events)], in the order of the events."""
    today = timezone.localdate()
    words = {today: "Today", today - timedelta(days=1): "Yesterday"}
    return [(day, words.get(day, ""), list(rows))
            for day, rows in groupby(events, key=lambda event: timezone.localdate(event.at))]


@needs("audit.view")
@require_safe
def audit(request):
    events = AuditEvent.objects.all()
    text = request.GET.get("q", "").strip()
    who = request.GET.get("who", "")
    if text:
        events = events.filter(Q(actor_name__icontains=text) | Q(object_label__icontains=text)
                               | Q(note__icontains=text))
    people = list(User.objects.order_by("username").only("pk", "username"))
    if who == SERVER:
        events = events.exclude(source="web")
    else:
        who = next((person.pk for person in people if str(person.pk) == who), "")
        if who:
            events = events.filter(actor=who)
    if start := _day(request.GET.get("from")):
        events = events.filter(at__gte=start)
    if end := _day(request.GET.get("to"), end=True):
        events = events.filter(at__lte=end)

    # Counted before a section is chosen, so that the others say whether there is something in them.
    counts = {}
    for action, number in events.order_by().values_list("action").annotate(Count("pk")):
        counts[section_of(action)] = counts.get(section_of(action), 0) + number
    sections = [{"key": key, "label": label, "icon": icon, "count": counts.get(key, 0)}
                for key, label, icon, _ in SECTIONS]

    kind = request.GET.get("area", "")
    chosen = request.GET.get("part", "")
    if chosen not in {section["key"] for section in sections}:
        chosen = SECTION_OF.get(kind, "")  # an address from before there were sections
    kinds = next((kinds for key, _, _, kinds in SECTIONS if key == chosen), [])
    if kind not in dict(kinds):
        kind = ""
    if chosen:
        events = events.filter(action__in=actions_in(chosen, kind))
    page = paginate(request, events, 50)
    return render(request, "manage/audit.html", {
        "section": "audit", "page": page, "days": _by_day(page.object_list), "sections": sections, "chosen": chosen,
        "total": sum(counts.values()), "kinds": kinds if len(kinds) > 1 else [], "kind": kind, "people": people,
        "who": who, "server": SERVER, "q": text, "filtered": bool(text or who or start or end or kind)})
