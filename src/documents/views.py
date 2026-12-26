import io
from decimal import Decimal
from urllib.parse import quote, urlencode

from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import content_disposition_header
from django.views.decorators.http import require_POST, require_safe

from core.address import is_ip, main_host, public_url
from core.models import SiteSettings
from core.web import apply_errors, needs
from inventory.models import Location
from inventory.search import find_items
from inventory.views import _csv, read_filters, ticked

from . import paper, reports, services
from .forms import EmailForm, HoldersForm, LabelForm, ReportForm
from .models import Document, OutgoingEmail
from .render import page_picture


def _numbers(values):
    return [int(v) for v in values if v.isascii() and v.isdigit() and len(v) < 10]


def _plain(options):
    """Form values in a shape the session can store."""
    return {k: float(v) if isinstance(v, Decimal) else v for k, v in options.items()}


@needs("inventory.export", "labels.print")
@require_POST
def pick(request):
    """The tick boxes in the catalogue end up here, on their way to a report or to labels."""
    if request.POST.get("all"):
        ids = list(find_items(**read_filters(request)).order_by("product__name", "number", "pk")
                   .values_list("pk", flat=True)[:reports.MAX_ITEMS])
    else:
        ids = ticked(request)
    if not ids:
        messages.error(request, "Tick at least one item first.")
        return redirect("catalogue")
    if request.POST.get("then") == "labels":
        request.session["label_targets"] = {"items": ids}
        return redirect("labels")
    request.session["report_items"] = ids
    return redirect("report")


def _latest(request, key, kind):
    return Document.objects.filter(pk=request.session.get(key), user=request.user, kind=kind).defer("pdf").first()


@needs("inventory.export")
def report(request):
    """Choose what goes in; see the finished pages beside it."""
    ids = request.session.get("report_items")
    if not ids:
        messages.error(request, "Tick the items you want in the report, then select Report.")
        return redirect("catalogue")
    options = {**ReportForm.defaults(), **request.session.get("report_options", {})}
    if options["group_by"] not in dict(reports.GROUPINGS):  # kept from before an update
        options["group_by"] = "category"
    form = ReportForm(request.POST or None, initial=options)
    problem = None
    if request.method == "GET" or form.is_valid():
        options = {**options, **form.cleaned_data} if request.method == "POST" else options
        try:
            document = services.make_report(request.actor, ids, options)
        except ValidationError as exc:
            problem = exc
            document = None
        else:
            request.session["report_document"] = str(document.pk)
            if request.method == "POST":
                # The title and text belong to this report; the rest is a preference worth keeping.
                request.session["report_options"] = {k: v for k, v in options.items() if k not in ("title", "message")}
    else:
        document = _latest(request, "report_document", "report")
    if problem:
        apply_errors(form, problem) if form.is_bound else messages.error(request, " ".join(problem.messages))
    return render(request, "documents/report.html", {
        "form": form, "document": document, "count": len(ids), "nav": "catalogue", **_sending(request, document)})


@needs("holders.view")
def holders_report(request):
    options = HoldersForm.defaults()
    if request.GET.get("show") in dict(reports.SHOWN):
        options["show"] = request.GET["show"]
    form = HoldersForm(request.POST or None, initial=options)
    document = None
    if request.method == "GET" or form.is_valid():
        try:
            document = services.make_holders_report(request.actor, form.cleaned_data if form.is_bound else options)
        except ValidationError as exc:
            messages.info(request, " ".join(exc.messages))
    return render(request, "documents/holders_report.html", {
        "form": form, "document": document, "nav": "loans", **_sending(request, document)})


@needs("inventory.export")
@require_safe
def shopping_list(request):
    try:
        document = services.make_shopping_list(request.actor)
    except ValidationError as exc:
        messages.info(request, " ".join(exc.messages))
        return redirect("attention")
    return render(request, "documents/shopping.html", {"document": document, "nav": "attention", **_sending(request, document)})


@needs("inventory.export")
@require_safe
def shopping_csv(request):
    out = io.StringIO()
    out.write("\ufeff")  # makes Excel read it as UTF-8
    try:
        services.write_shopping_csv(request.actor, out)
    except ValidationError as exc:
        messages.info(request, " ".join(exc.messages))
        return redirect("attention")
    return _csv(out.getvalue(), f"shopping-list-{timezone.localdate():%Y-%m-%d}.csv")


def _sending(request, document):
    """What the send section needs. Without a mail server, people use their own mail app."""
    if document is None:
        return {}
    text = f"{document.title}\n{document.count} item{'' if document.count == 1 else 's'}. The report is attached as a PDF."
    return {
        "mail_enabled": settings.MAIL_ENABLED, "file_name": services.file_name(document),
        "email_form": EmailForm(initial={"subject": document.title, "body": text}),
        "mailto": f"mailto:?{urlencode({'subject': document.title, 'body': text}, quote_via=quote)}"}


@needs("reports.send")
def send(request, pk):
    document = get_object_or_404(Document, pk=pk, user=request.user, kind="report")
    form = EmailForm(request.POST or None, initial={"subject": document.title})
    if request.method == "POST" and form.is_valid():
        try:
            email = services.queue_email(request.actor, document, **form.cleaned_data)
        except ValidationError as exc:
            apply_errors(form, exc)
        else:
            messages.success(request, f"On its way to {', '.join(email.to)}.")
            return redirect("sent")
    return render(request, "documents/send.html", {"form": form, "document": document, "nav": "catalogue"})


@needs("reports.send")
@require_safe
def sent(request):
    emails = OutgoingEmail.objects.filter(requested_by=request.user).defer("pdf")[:30]
    return render(request, "documents/sent.html", {"emails": emails, "nav": "catalogue"})


# --- Labels -----------------------------------------------------------------

def _is_temporary(host):
    """An IP address or “localhost” on a label stops working when the server's address changes."""
    return is_ip(host) or host == "localhost"


def _label_address(request):
    return request.build_absolute_uri("/").rstrip("/") if settings.DEBUG else public_url()


@needs("labels.print")
def labels(request):
    if request.method == "GET":
        chosen = Location.objects.active()
        if numbers := _numbers(request.GET.getlist("n")):
            request.session["label_targets"] = {"places": list(chosen.filter(pk__in=numbers).values_list("pk", flat=True))}
        elif "ticked" in request.GET:  # not the labels of last time, which are still in the session
            messages.error(request, "Tick the places you want labels for first, or use “Print all labels”.")
            return redirect("locations")
        elif request.GET.get("room"):
            request.session["label_targets"] = {
                "places": list(chosen.filter(room=request.GET["room"]).values_list("pk", flat=True))}
        elif request.GET.get("all"):
            request.session["label_targets"] = {"places": list(chosen.values_list("pk", flat=True)[:paper.MAX_LABELS])}
        elif items := _numbers(request.GET.get("item", "").split(",")):
            request.session["label_targets"] = {"items": items[:paper.MAX_LABELS]}
            if request.GET.get("owner"):  # from “My items”: the label says whose it is
                chosen = {**LabelForm.defaults(), **request.session.get("label_options", {})}
                request.session["label_options"] = {**_plain(chosen), "show": [*{*chosen["show"], "owner"}]}
    targets = request.session.get("label_targets") or {}
    if not any(targets.values()):
        messages.error(request, "Tick the items or places you want labels for first.")
        return redirect("catalogue")
    options = {**LabelForm.defaults(), **request.session.get("label_options", {})}
    form = LabelForm(request.POST or None, initial=options)
    document = None
    if request.method == "GET" or form.is_valid():
        options = {**options, **form.cleaned_data} if request.method == "POST" else options
        try:
            document = services.make_labels(request.actor, targets, options, _label_address(request))
        except ValidationError as exc:
            if form.is_bound:
                apply_errors(form, exc)
            else:
                messages.error(request, " ".join(exc.messages))
        else:
            request.session["label_document"] = str(document.pk)
            request.session["label_options"] = {**_plain(options), "skip": 0}
    else:
        document = _latest(request, "label_document", "labels")
    return render(request, "documents/labels.html", {
        "form": form, "document": document, "presets": paper.PRESETS, "strips": paper.STRIPS,
        "paper": paper, "nav": "catalogue",
        "count": sum(len(v) for v in targets.values()), "address": _label_address(request),
        "temporary_address": _is_temporary(main_host()), "public": SiteSettings.load().public_labels,
        "file_name": services.file_name(document) if document else ""})


# --- The files themselves ---------------------------------------------------

@require_safe
def pdf(request, pk):
    document = get_object_or_404(Document, pk=pk, user=request.user)
    response = HttpResponse(bytes(document.pdf), content_type="application/pdf")
    response.headers["Content-Disposition"] = content_disposition_header(
        "download" in request.GET, services.file_name(document))
    # Browsers show PDFs with a built-in viewer that brings its own styles.
    response.headers["Content-Security-Policy"] = "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'"
    return response


@require_safe
def page(request, pk, number):
    document = get_object_or_404(Document, pk=pk, user=request.user)
    if not 1 <= number <= document.pages:
        raise Http404
    response = HttpResponse(page_picture(bytes(document.pdf), number), content_type="image/png")
    response.headers["Cache-Control"] = "private, max-age=3600"
    return response
