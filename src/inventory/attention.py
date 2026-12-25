"""The page “Needs attention”: what runs low, ran out, expires, can't be used or wasn't checked. It changes nothing."""
from django.db.models import Prefetch, prefetch_related_objects
from django.shortcuts import render
from django.views.decorators.http import require_safe

from core.models import SiteSettings

from .alerts import BUY, REFILL, find_alerts, find_dates, find_gone, find_stopped, find_unchecked, inside
from .models import Loan, Stock

SHOWN = 100  # rows in one section
# key, title, title of the short summary
SECTIONS = [("none", "We don't have this", "We don't have"), ("buy", "Buy", "To buy"), ("refill", "Refill", "To refill"),
            ("stopped", "Can't be used now", "Can't be used now"), ("dates", "Dates", "Dates near or past"),
            ("unchecked", "Not checked for a long time", "Not checked for a long time")]


def low_and_gone():
    """(what runs low, what isn't there at all). Together they are what to buy or refill."""
    alerts = find_alerts()
    return [a for a in alerts if not a.none], [a for a in alerts if a.none] + find_gone(alerts)


def to_buy():
    low, gone = low_and_gone()
    return sorted([*gone, *(a for a in low if a.kind == BUY)], key=lambda a: str(a).lower())


def _is_mine(actor, item):
    """Somebody's own thing is their business, and that of people who manage it. Never a colleague's."""
    return not item.is_personal or actor.can("holders.manage") or bool(actor.user and item.owner_id == actor.user.pk)


def collect(actor):
    """[(key, title, short title, rows)], only what has something."""
    low, gone = low_and_gone() if SiteSettings.load().low_stock_enabled else ([], [])
    found = {"none": gone, "buy": [a for a in low if a.kind == BUY], "refill": [a for a in low if a.kind == REFILL],
             "stopped": [i for i in find_stopped() if _is_mine(actor, i)],
             "dates": [a for a in find_dates() if a.shared or _is_mine(actor, a.item)],
             "unchecked": [i for i in find_unchecked() if _is_mine(actor, i)]}
    return [(key, title, short, found[key]) for key, title, short in SECTIONS if found[key]]


def _add_sources(alerts):
    """Where the place to refill can be filled from: `sources` is [(place, how many)], the fullest first."""
    places = {}
    for alert in alerts:
        alert.sources = []
        places.setdefault(alert.place, {})[alert.product.pk] = alert
    for place, wanted in places.items():
        for stock in Stock.objects.filter(item__product__in=wanted, item__is_archived=False, item__owner_name="",
                                          quantity__gt=0).exclude(inside(place)).select_related("item", "location"):
            alert = wanted[stock.item.product_id]
            label = alert.product.condition(stock.item.condition)
            if label is None or label["counts"] and not label["stops"]:
                alert.sources.append((stock.location, stock.quantity))
    for alert in alerts:
        together = {}
        for place, quantity in alert.sources:
            together[place] = together.get(place, 0) + quantity
        alert.sources = sorted(together.items(), key=lambda row: (-row[1], str(row[0])))[:3]


@require_safe
def attention(request):
    sections, items = [], []
    for key, title, _, rows in collect(request.actor):
        shown = rows[:SHOWN]
        if key == "refill":
            _add_sources(shown)
        elif key in ("stopped", "unchecked"):
            items += shown
        elif key == "dates":
            items += [a.item for a in shown if not a.shared]
        sections.append({"key": key, "title": title, "rows": shown, "count": len(rows), "more": len(rows) - len(shown)})
    prefetch_related_objects(items, "stock__location", Prefetch(
        "loans", Loan.objects.open().select_related("holder"), to_attr="open_loans"))
    return render(request, "inventory/attention.html", {
        "sections": sections, "buying": any(s["key"] in ("none", "buy") for s in sections)})
