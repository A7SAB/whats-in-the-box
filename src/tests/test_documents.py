import io
import re
import smtplib
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from unittest import mock

import pypdfium2
from django.core import mail
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, override_settings
from django.utils import timezone

from audit.models import AuditEvent
from core.actor import Actor
from core.models import SiteSettings
from documents import paper, reports, services
from documents.forms import LabelForm, ReportForm
from documents.management.commands.run_mailer import WAITS, deliver_one
from documents.models import Document, OutgoingEmail
from documents.render import FontsOnly, page_count, page_picture
from inventory import services as inventory
from inventory.models import Category, Item, Location

from .helpers import CLI, AppTestCase

A4 = (210, 297)


def read(pdf):
    """[(width, height, text)] of every page, in millimetres."""
    document = pypdfium2.PdfDocument(bytes(pdf))
    return [(*(round(side * 25.4 / 72) for side in page.get_size()), page.get_textpage().get_text_range())
            for page in document]


class LabelGeometry(SimpleTestCase):
    def test_every_allowed_size_stays_on_the_paper(self):
        for width in range(paper.MIN_WIDTH, paper.MAX_WIDTH + 1):
            for height in range(paper.MIN_HEIGHT, paper.MAX_HEIGHT + 1, 3):
                sheet, plan = paper.Sheet(width, height), paper.design(width, height)
                self.assertGreaterEqual(sheet.per_page, 1)
                left, top = sheet.position(sheet.per_page - 1)
                self.assertLessEqual(left + width, paper.A4_WIDTH - paper.MARGIN)
                self.assertLessEqual(top + height, paper.A4_HEIGHT - paper.MARGIN)
                self.assertGreaterEqual(plan.qr, paper.MIN_QR)
                self.assertLessEqual(plan.qr, min(width, height))
                self.assertGreater(plan.text_width, 15, (width, height))
                self.assertGreater(plan.text_height, 8, (width, height))

    def test_text_is_shortened_rather_than_cut_off(self):
        plan = paper.design(paper.MIN_WIDTH, paper.MIN_HEIGHT)
        size, _, _, name, details = paper.fit("", "Uninterruptible power supply battery module " * 4, ["a" * 60] * 4, plan)
        self.assertGreaterEqual(size, 7)
        self.assertTrue(name.endswith("…"))
        self.assertEqual(details, [])

    def test_ready_made_sizes_are_allowed(self):
        for name, width, height in paper.PRESETS:
            form = LabelForm({**LabelForm.defaults(), "width": width, "height": height})
            self.assertTrue(form.is_valid(), name)

    def test_sizes_outside_the_limits_are_refused(self):
        for width, height in ((44, 55), (195, 55), (95, 21), (95, 282), ("", 55), ("abc", 55), ("NaN", 55), (-5, 55)):
            self.assertFalse(LabelForm({**LabelForm.defaults(), "width": width, "height": height}).is_valid(), width)


class Labels(AppTestCase):
    def make(self, **options):
        defaults = LabelForm.defaults()
        return services.make_labels(Actor.web(self.standard), options.pop("targets", {"places": [self.box.pk]}),
                                    {**defaults, **options}, "https://inventory.branch.example.com")

    def test_paper_is_always_a4(self):
        for width, height in ((45, 22), (95, 55), (194, 281), (60.5, 200)):
            for page in read(self.make(width=width, height=height, copies=3).pdf):
                self.assertEqual(page[:2], A4)

    def test_smallest_label_can_be_scanned(self):
        """Rendered as an ordinary 300 dpi printer would, then read back."""
        try:
            import cv2
            import numpy
        except ImportError:
            self.skipTest("OpenCV isn't installed")
        pdf = self.make(width=45, height=22).pdf
        page = pypdfium2.PdfDocument(bytes(pdf))[0].render(scale=300 / 72).to_pil().convert("L")
        dots = 300 / 25.4
        label = page.crop([round(v * dots) for v in (8, 8, 8 + 45, 8 + 22)])
        text, _, _ = cv2.QRCodeDetector().detectAndDecode(numpy.array(label))
        self.assertEqual(text, f"https://inventory.branch.example.com/b/{self.box.pk}-{self.box.code}")

    def test_strips_grow_with_their_text(self):
        """A shelf strip has one height, and is as long as what is on it."""
        long = Location.objects.create(room="Server Room", cabinet="Cabinet 2", spot="Spare parts for access points")
        short = Location.objects.create(room="Store", spot="A1")
        document = self.make(targets={"places": [long.pk, short.pk, self.box.pk]}, shape="strip", strip_height=20)
        width, height, text = read(document.pdf)[0]
        self.assertEqual((width, height), A4)
        self.assertIn("Server Room, Cabinet 2", text)
        wide, narrow = (paper.strip(20, "1", name, ["Store"]) for name in (long.spot, short.spot))
        self.assertGreater(wide.width, narrow.width * 1.5)
        self.assertEqual(wide.size, narrow.size)
        endless = paper.strip(20, "1", "Word " * 60, [])
        self.assertLessEqual(endless.width, paper.MAX_WIDTH)
        self.assertEqual(paper.flow([100, 90, 50], 20), [(0, 8, 8), (0, 111, 8), (0, 8, 31)])
        self.assertEqual({page for page, _, _ in paper.flow([194] * 13, 20)}, {0, 1})

    def test_narrowest_strip_can_be_scanned(self):
        try:
            import cv2
            import numpy
        except ImportError:
            self.skipTest("OpenCV isn't installed")
        pdf = self.make(shape="strip", strip_height=paper.MIN_STRIP).pdf
        page = pypdfium2.PdfDocument(bytes(pdf))[0].render(scale=300 / 72).to_pil().convert("L")
        dots = 300 / 25.4
        label = page.crop([round(v * dots) for v in (8, 8, 8 + 22, 8 + paper.MIN_STRIP)])
        text, _, _ = cv2.QRCodeDetector().detectAndDecode(numpy.array(label))
        self.assertEqual(text, f"https://inventory.branch.example.com/b/{self.box.pk}-{self.box.code}")

    def test_strip_without_a_code_may_be_narrower(self):
        self.sign_in(self.standard)
        self.client.get(f"/labels/?n={self.box.pk}")
        data = {"shape": "strip", "strip_height": 9, "width": 95, "height": 55, "copies": 1, "skip": 0}
        self.assertNotContains(self.client.post("/labels/", data), "field-error")
        self.assertContains(self.client.post("/labels/", {**data, "code": "on"}), "at least 14 mm")

    def test_copies_and_used_labels(self):
        document = self.make(copies=10, skip=6)  # 8 per sheet: 2 on the first, 8 on the second
        self.assertEqual((document.count, document.pages), (10, 2))
        first, second = read(document.pdf)
        self.assertEqual((first[2].count("Store"), second[2].count("Store")), (2, 8))

    def test_too_many(self):
        with self.assertRaises(ValidationError):
            self.make(targets={"places": [self.box.pk] * 1, "items": [self.make_item(f"Item {n}").pk for n in range(30)]},
                      copies=20)

    def test_item_labels(self):
        item = self.make_item("كابل شبكة", serial_number="SN-9")
        document = self.make(targets={"items": [item.pk]})
        self.assertIn("SN-9", read(document.pdf)[0][2])
        self.sign_in(self.viewer)
        self.assertRedirects(self.client.get(f"/i/{item.pk}"), f"/items/{item.pk}/")

    def test_page_shows_a_preview_and_remembers_the_size(self):
        self.sign_in(self.standard)
        page = self.client.get(f"/labels/?n={self.box.pk}")
        picture = re.search(r'src="(/documents/[\w-]+/page/1/)"', page.content.decode())[1]
        self.assertTrue(self.client.get(picture).content.startswith(b"\x89PNG"))
        data = {"shape": "fixed", "copies": 1, "skip": 0, "width": 120, "height": 60}
        self.client.post("/labels/", data)
        self.assertContains(self.client.get(f"/labels/?n={self.shelf.pk}"), 'value="120')
        page = self.client.post("/labels/", {**data, "width": 10})
        self.assertContains(page, "greater than or equal to 45")


class Preview(SimpleTestCase):
    def test_pages_can_be_asked_for_at_the_same_time(self):
        document = pypdfium2.PdfDocument.new()
        for _ in range(3):
            document.new_page(200, 200)
        out = io.BytesIO()
        document.save(out)
        pdf = out.getvalue()
        with ThreadPoolExecutor(8) as pool:
            found = list(pool.map(lambda n: (page_count(pdf), page_picture(pdf, n % 3 + 1, 100)[:4]), range(300)))
        self.assertEqual(set(found), {(3, b"\x89PNG")})


class Reports(AppTestCase):
    def test_no_logo_and_the_details_line_is_a_choice(self):
        item = self.make_item("Cable")
        plain, about = (read(services.make_report(Actor.web(self.standard), [item.pk], {
            **ReportForm.defaults(), "about": on}).pdf)[0][2] for on in (False, True))
        self.assertNotIn("Made by", plain)
        self.assertNotIn("What's in the Box", plain)
        self.assertIn("Made by", about)
        self.assertIn("What's in the Box", about)

    def setUp(self):
        self.pen = self.make_item("Blue pen", 48, manufacturer="Pilot", category=Category.objects.get(name="Stationery"))
        self.switch = self.make_item("Catalyst", 1, manufacturer="Cisco", model_number="C9200",
                                     serial_number="FOC1")

    def make(self, ids=None, user=None, **options):
        return services.make_report(Actor.web(user or self.standard), ids or [self.pen.pk, self.switch.pk],
                                    {**ReportForm.defaults(), **options})

    def test_each_category_gets_its_own_columns(self):
        _, sections = reports.build([self.pen.pk, self.switch.pk], ReportForm.defaults(), CLI)
        columns = {s.title: [k for k, _ in s.columns] for s in sections}
        self.assertNotIn("serial_number", columns["Stationery"])  # empty for all of them, so left out
        self.assertIn("serial_number", columns["Switches"])

    def test_ticked_details_decide_the_contents(self):
        text = read(self.make(details=["quantity"]).pdf)[0][2]
        self.assertIn("48 pcs", text)
        self.assertNotIn("Cisco", text)
        self.assertIn("Catalyst", read(self.make(details=[]).pdf)[0][2])  # the name is always there

    def test_a4_in_both_directions_and_every_option(self):
        everything = [key for key, _, _ in reports.DETAILS]
        for layout in ("table", "cards"):
            for group_by, _ in reports.GROUPINGS:
                for orientation, size in (("portrait", A4), ("landscape", A4[::-1])):
                    document = self.make(layout=layout, group_by=group_by, orientation=orientation, details=everything,
                                         tick_boxes=True, signature=True, message="<b>hello</b>")
                    for page in read(document.pdf):
                        self.assertEqual(page[:2], size)
                    self.assertIn("<b>hello</b>", read(document.pdf)[0][2])  # shown as text, not as markup

    def test_group_by_location_counts_each_place(self):
        inventory.adjust_stock(CLI, self.pen, self.box, 7)
        _, sections = reports.build([self.pen.pk], {**ReportForm.defaults(), "group_by": "location"}, CLI)
        self.assertEqual({s.title: s.units for s in sections}, {str(self.shelf): 48, str(self.box): 7})

    def test_long_reports_run_over_several_pages_with_headings(self):
        ids = [self.make_item(f"Item number {n}", n).pk for n in range(120)]
        pages = read(self.make(ids).pdf)
        self.assertGreater(len(pages), 2)
        for number, page in enumerate(pages, 1):
            self.assertIn("Quantity", page[2])
            self.assertIn(f"Page {number} of {len(pages)}", page[2])

    def test_pick_then_preview(self):
        self.sign_in(self.standard)
        self.assertRedirects(self.client.get("/report/"), "/items/")
        response = self.client.post("/items/pick/", {
            "items": f"{self.pen.pk},abc,99999", "item": [f"{self.switch.pk},{self.pen.pk}"],
                                                     "then": "report"}, follow=True)
        self.assertContains(response, "Report on 2 items")
        response = self.client.post("/items/pick/", {"all": "1", "q": "pen", "then": "report"}, follow=True)
        self.assertContains(response, "Report on 1 item")
        self.assertContains(self.client.post("/items/pick/", {"then": "report"}, follow=True), "Tick at least one")
        self.assertContains(self.client.post("/report/", {**ReportForm.defaults(), "title": ""}), "This field is required")

    def test_documents_belong_to_their_maker(self):
        document = self.make()
        for path in ("", "page/1/", "send/"):
            self.assertEqual(self.sign_in(self.manager, self.client_class())
                             .get(f"/documents/{document.pk}/{path}").status_code, 404, path)
        client = self.sign_in(self.standard, self.client_class())
        response = client.get(f"/documents/{document.pk}/")
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertEqual(client.get(f"/documents/{document.pk}/page/99/").status_code, 404)

    def test_view_only_accounts_cannot(self):
        client = self.sign_in(self.viewer, self.client_class())
        self.assertNotContains(client.get("/items/"), 'id="picked"')
        for path in ("/items/pick/", "/report/", "/labels/", "/report/sent/"):
            self.assertIn(client.get(path).status_code, (403, 405), path)

    def test_old_documents_are_removed(self):
        for _ in range(8):
            self.make()
        self.assertEqual(Document.objects.count(), services.KEEP_PER_PERSON)
        Document.objects.update(created_at=timezone.now() - timedelta(days=2))
        services.purge()
        self.assertFalse(Document.objects.exists())

    def test_nothing_but_fonts_can_be_loaded(self):
        for address in ("http://169.254.169.254/", "https://example.com/x.png", "file:///etc/passwd",
                        "file:///run/secrets/db_password"):
            with self.assertRaises(ValueError):
                FontsOnly().fetch(address)


@override_settings(MAIL_ENABLED=True, EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
                   DEFAULT_FROM_EMAIL="inventory@example.com")
class Email(AppTestCase):
    def setUp(self):
        self.document = services.make_report(Actor.web(self.standard), [self.make_item().pk], ReportForm.defaults())
        self.sign_in(self.standard)

    def send(self, to="boss@example.com", subject="Stock"):
        return self.client.post(f"/documents/{self.document.pk}/send/", {"to": to, "subject": subject, "body": "Hello"})

    def test_the_web_side_only_queues(self):
        self.assertRedirects(self.send("a@example.com; b@example.com, a@example.com"), "/report/sent/")
        self.assertEqual(mail.outbox, [])
        self.assertEqual(OutgoingEmail.objects.get().to, ["a@example.com", "b@example.com"])
        self.assertTrue(deliver_one())
        self.assertFalse(deliver_one())
        message = mail.outbox[0]
        name, content, kind = message.attachments[0]
        self.assertEqual((message.subject, message.from_email, kind), ("Stock", "inventory@example.com", "application/pdf"))
        self.assertTrue(name.endswith(".pdf") and content.startswith(b"%PDF"))
        sent = OutgoingEmail.objects.get()
        self.assertEqual((sent.status, sent.pdf), ("sent", None))
        self.assertEqual(AuditEvent.objects.filter(action__startswith="report.").count(), 3)

    def test_bad_recipients(self):
        for to in ("", "nobody", "a@example.com\nBcc: x", ",".join(f"u{n}@example.com" for n in range(11))):
            self.assertEqual(self.send(to).status_code, 200, to)
        self.assertFalse(OutgoingEmail.objects.exists())

    def test_header_injection(self):
        self.send(subject="Hi\r\nBcc: victim@example.com")
        self.assertNotIn("\n", OutgoingEmail.objects.get().subject)

    def test_allowed_domains(self):
        SiteSettings.load()
        SiteSettings.objects.update(email_domains="example.com, @branch.example.org")
        self.assertContains(self.send("spy@evil.test"), "Reports can only go to")
        self.assertEqual(self.send("ok@branch.example.org").status_code, 302)

    def test_hourly_limit(self):
        for _ in range(services.EMAILS_PER_HOUR):
            self.send()
        self.assertContains(self.send(), "up to 20 emails an hour")

    def test_retry_then_give_up(self):
        self.send()
        with mock.patch("django.core.mail.EmailMessage.send", side_effect=OSError("no route")):
            for attempt in range(len(WAITS) + 1):
                self.assertEqual(OutgoingEmail.objects.get().attempts, attempt)
                OutgoingEmail.objects.update(next_try=timezone.now())
                deliver_one()
        failed = OutgoingEmail.objects.get()
        self.assertEqual((failed.status, failed.pdf), ("failed", None))
        self.assertContains(self.client.get("/report/sent/"), "no route")

    def test_wrong_password_is_not_retried(self):
        self.send()
        with mock.patch("django.core.mail.EmailMessage.send", side_effect=smtplib.SMTPAuthenticationError(535, b"no")):
            deliver_one()
        self.assertEqual(OutgoingEmail.objects.get().status, "failed")

    def test_without_a_mail_server(self):
        with self.settings(MAIL_ENABLED=False):
            self.assertContains(self.send(), "Email isn&#x27;t set up")
            self.client.post("/items/pick/", {"items": str(Item.objects.get().pk), "then": "report"})
            self.assertContains(self.client.get("/report/"), "mailto:?")
