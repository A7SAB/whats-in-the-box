"""Making documents and sending them."""
import csv
from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.utils import timezone

from audit.log import record
from core.models import SiteSettings
from inventory.attention import to_buy
from inventory.csv_io import _guard
from inventory.models import Item, Location

from . import paper, render, reports
from .models import Document, OutgoingEmail

KEEP = timedelta(days=1)
KEEP_PER_PERSON = 6
EMAILS_PER_HOUR = 20
MAX_RECIPIENTS = 10


def _store(actor, kind, title, pdf, count):
    with transaction.atomic():
        document = Document.objects.create(user=actor.user, kind=kind, title=title, pdf=pdf, count=count,
                                           pages=render.page_count(pdf))
        old = Document.objects.filter(user=actor.user).values_list("pk", flat=True)[KEEP_PER_PERSON:]
        Document.objects.filter(pk__in=list(old)).delete()
    return document


def make_report(actor, ids, options):
    actor.require("inventory.export")
    items, sections = reports.build(ids, options, actor)
    if not items:
        raise ValidationError("Tick at least one item first.")
    now = timezone.localtime()
    pdf = render.make_pdf("pdf/report.html", {
        "site_name": SiteSettings.load().site_name if options["about"] else "",
        "options": options, "sections": sections, "made_at": now,
        "made_by": actor.user.display_name, "count": len(items), "units": sum(s.units for s in sections),
        "orientation": reports.orientation(sections, options), "show_title": options["group_by"] != "none"})
    document = _store(actor, "report", options["title"], pdf, len(items))
    record(actor, "report.created", note=f"{document.title}: {len(items)} items, {document.pages} pages")
    return document


def make_holders_report(actor, options):
    """Who has what. Only for people who may know, whatever else they may do with reports."""
    actor.require("holders.view")
    count, sections = reports.build_holders(options)
    if not count:
        raise ValidationError("Nothing is out, so there is nothing to report.")
    options = {**options, "layout": "table", "tick_boxes": False, "about": True, "orientation": "landscape", "message": ""}
    pdf = render.make_pdf("pdf/report.html", {
        "site_name": SiteSettings.load().site_name, "options": options, "sections": sections,
        "made_at": timezone.localtime(), "made_by": actor.user.display_name, "orientation": "landscape",
        "summary": f"{count} {'entry' if count == 1 else 'entries'}", "show_title": options["group_by"] != "none"})
    document = _store(actor, "report", options["title"], pdf, count)
    record(actor, "report.created", note=f"{document.title}: {count} entries, {document.pages} pages")
    return document


def _shopping(actor):
    actor.require("inventory.export")
    alerts = to_buy()
    if not alerts:
        raise ValidationError("There is nothing to buy right now.")
    return alerts


def make_shopping_list(actor):
    """What to buy, with a box to tick for each."""
    section = reports.build_shopping(_shopping(actor))
    count, now = len(section.rows), timezone.localtime()
    title = f"Shopping list {now:%d %B %Y}"
    paper_side = reports.orientation([section], {"orientation": "auto", "layout": "table"})
    pdf = render.make_pdf("pdf/report.html", {
        "site_name": SiteSettings.load().site_name, "sections": [section], "made_at": now,
        "options": {"title": title, "layout": "table", "tick_boxes": True, "about": True},
        "made_by": actor.user.display_name, "orientation": paper_side,
        "summary": f"{count} thing{'' if count == 1 else 's'} to buy", "show_title": False})
    document = _store(actor, "report", title, pdf, count)
    record(actor, "report.created", note=f"{title}: {count} entries, {document.pages} pages")
    return document


def write_shopping_csv(actor, stream):
    rows = reports.shopping_rows(_shopping(actor))
    writer = csv.writer(stream)
    writer.writerow(["What", *(label for _, label in reports.SHOPPING)])
    for name, values in rows:
        writer.writerow([_guard(v) for v in (name, *(values[key] for key, _ in reports.SHOPPING))])
    record(actor, "inventory.exported", note=f"Shopping list: {len(rows)} entries")


def _place_label(place, show):
    details = [place.inside] if place.inside and "place" in show else []
    return {"address": f"/b/{place.pk}-{place.code}", "number": str(place.pk) if "number" in show else "",
            "name": place.short_name, "details": details}


def _item_label(item, show):
    details = []
    if "condition" in show and item.condition_label:
        details.append(item.condition_label["name"])
    if "batch" in show and (item.batch or item.expires):
        details.append(", ".join(filter(None, [item.batch and f"Batch {item.batch}",
                                               item.expires and f"Expires {item.expires:%d %b %Y}"])))
    if "serial" in show and item.serial_number:
        details.append(f"S/N {item.serial_number}")
    if "model" in show and (item.manufacturer or item.model_number):
        details.append(f"{item.manufacturer} {item.model_number}".strip())
    if "owner" in show and item.is_personal:
        details.insert(0, f"Belongs to {item.owned_by}")  # the last details go first when space runs out
    if "place" in show:
        details += [str(s.location) for s in item.stock.all() if s.quantity][:1]
    if "category" in show:
        details.append(item.category.name)
    return {"address": f"/i/{item.pk}-{item.code}", "number": "", "name": str(item), "details": details}


def make_labels(actor, targets, options, base_url):
    """Labels for items and places at an exact size, as many to a sheet as fit."""
    actor.require("labels.print")
    show = options["show"]
    places = Location.objects.filter(pk__in=targets.get("places", [])).order_by("room", "cabinet", "pk")
    items = Item.objects.filter(pk__in=targets.get("items", [])).with_product() \
        .prefetch_related("stock__location").order_by("product__name", "product", "variant__name", "number", "id")
    wanted = [_place_label(p, show) for p in places] + [_item_label(i, show) for i in items]
    if not wanted:
        raise ValidationError("Tick something to make labels for first.")
    if len(wanted) * options["copies"] > paper.MAX_LABELS:
        raise ValidationError(f"You can make up to {paper.MAX_LABELS} labels at once.")
    site_name = SiteSettings.load().site_name
    for label in wanted:
        label["details"] += [site_name] if "site" in show else []
    if options["shape"] == "strip":
        labels, context = _strips(wanted, options, base_url)
        height = float(options["strip_height"])
        title = f"Shelf strips {height:g} mm"
        pdf = render.make_pdf("pdf/strips.html", {**context, "title": title})
    else:
        width, height = float(options["width"]), float(options["height"])
        labels, context = _same_size(wanted, options, base_url, width, height)
        title = f"Labels {width:g} x {height:g} mm"
        pdf = render.make_pdf("pdf/labels.html", {**context, "title": title})
    document = _store(actor, "labels", title, pdf, len(labels))
    record(actor, "labels.created", note=f"{len(labels)} labels, {title}")
    return document


def _strips(wanted, options, base_url):
    """For the edge of a shelf: one height, each as long as its text."""
    labels = []
    for label in wanted:
        made = paper.strip(float(options["strip_height"]), label["number"], label["name"], label["details"],
                           code=options["code"], shortest=float(options["strip_width"] or 0),
                           two_lines=any(other["details"] for other in wanted))
        labels += [{"strip": made, "qr": render.qr_picture(base_url + label["address"], border=2) if made.qr else ""}
                   ] * options["copies"]
    pages = []
    places = paper.flow([label["strip"].width for label in labels], float(options["strip_height"]))
    for label, (page, left, top) in zip(labels, places, strict=True):
        if page >= len(pages):
            pages.append([])
        pages[page].append({**label, "left": left, "top": top})
    return labels, {"pages": pages, "cut_lines": options["cut_lines"]}


def _same_size(wanted, options, base_url, width, height):
    sheet, design = paper.Sheet(width, height), paper.design(width, height)
    # Labels printed together should look alike, so most share one type size. Only
    # those with too much text for it go smaller.
    sizes = sorted(paper.fit(w["number"], w["name"], w["details"], design)[0] for w in wanted)
    common = sizes[len(sizes) // 4]
    labels = []
    for label in wanted:
        size, number_size, detail_size, name, details = paper.fit(
            label["number"], label["name"], label["details"], design, common)
        labels += [{**label, "qr": render.qr_picture(base_url + label["address"]), "name": name, "details": details,
                    "size": size, "number_size": number_size, "detail_size": detail_size}] * options["copies"]
    skip = min(options["skip"], sheet.per_page - 1)
    pages = []
    for index, label in enumerate(labels, start=skip):
        if index // sheet.per_page >= len(pages):
            pages.append([])
        left, top = sheet.position(index % sheet.per_page)
        pages[-1].append({**label, "left": left, "top": top})
    return labels, {"pages": pages, "width": width, "height": height, "design": design,
                    "cut_lines": options["cut_lines"]}


def file_name(document):
    name = " ".join("".join(ch if ch.isalnum() or ch in " .-" else " " for ch in document.title).split())
    return f"{name[:80].strip(' .') or 'Document'}.pdf"


def _allowed_domains():
    return {d.strip().lower().lstrip("@") for d in SiteSettings.load().email_domains.replace("\n", ",").split(",")
            if d.strip()}


def clean_recipients(text):
    addresses = list(dict.fromkeys(a.strip() for a in text.replace(";", ",").replace("\n", ",").split(",") if a.strip()))
    if not addresses:
        raise ValidationError("Enter at least one email address.")
    if len(addresses) > MAX_RECIPIENTS:
        raise ValidationError(f"You can send to up to {MAX_RECIPIENTS} addresses at once.")
    domains = _allowed_domains()
    for address in addresses:
        try:
            validate_email(address)
        except ValidationError as exc:
            raise ValidationError(f"“{address}” isn't an email address.") from exc
        if domains and address.rsplit("@", 1)[1].lower() not in domains:
            raise ValidationError(f"Reports can only go to: {', '.join(sorted(domains))}. {address} is somewhere else.")
    return addresses


@transaction.atomic
def queue_email(actor, document, *, to, subject, body):
    actor.require("reports.send")
    if not settings.MAIL_ENABLED:
        raise ValidationError("Email isn't set up on this server.")
    if document.kind != "report" or document.user_id != actor.user.pk:
        raise ValidationError("Only your own reports can be sent.")
    addresses = clean_recipients(to)
    hour = timezone.now() - timedelta(hours=1)
    if OutgoingEmail.objects.filter(requested_by=actor.user, created_at__gt=hour).count() >= EMAILS_PER_HOUR:
        raise ValidationError(f"You can send up to {EMAILS_PER_HOUR} emails an hour. Try again later.")
    email = OutgoingEmail(requested_by=actor.user, to=addresses, reply_to=actor.user.email,
                          subject=" ".join(subject.split()), body=body, filename=file_name(document),
                          pdf=bytes(document.pdf), next_try=timezone.now())
    email.full_clean()
    email.save()
    record(actor, "report.emailed", note=f"{document.title} to {', '.join(addresses)}")
    return email


def purge():
    Document.objects.filter(created_at__lt=timezone.now() - KEEP).delete()
    OutgoingEmail.objects.exclude(status="waiting").filter(created_at__lt=timezone.now() - timedelta(days=90)).delete()
