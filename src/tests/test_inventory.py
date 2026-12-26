import io
import threading
from datetime import timedelta
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import DatabaseError, IntegrityError, connection, connections, transaction
from django.test import TransactionTestCase
from django.utils import timezone
from PIL import Image

from audit.log import ACTIONS
from audit.models import AuditEvent
from audit.sections import section_of
from core.actor import Actor
from inventory import csv_io, services
from inventory.models import Attachment, Category, Group, Item, Location, Product, Stock
from inventory.search import find_items, find_models, sort_models

from .helpers import CLI, AppTestCase, KeepsAuditTrigger


class Items(AppTestCase):
    def test_defaults_are_present(self):
        self.assertEqual({c.name: c.icon for c in Category.objects.all()}, {
            "Switches": "ethernet-port", "Firewalls": "brick-wall-shield", "Access Points": "wifi",
            "Miscellaneous": "package", "Stationery": "pencil-ruler", "Cable Management": "cable"})

    def test_add_with_only_the_basics(self):
        self.sign_in(self.manager)
        response = self.client.post("/items/new/", {
            "name": "Stapler", "category": Category.objects.get(name="Stationery").pk,
            "stock-TOTAL_FORMS": 1, "stock-INITIAL_FORMS": 0,
            "stock-0-location": self.shelf.pk, "stock-0-quantity": 3})
        item = Item.objects.get()
        self.assertRedirects(response, f"/items/{item.pk}/")
        self.assertEqual((item.created_by, item.stock.get().quantity), (self.manager, 3))

    def test_mistakes_are_shown_and_nothing_is_saved(self):
        self.sign_in(self.manager)
        page = self.client.post("/items/new/", {
            "name": "x", "category": self.category.pk, "stock-TOTAL_FORMS": 1, "stock-INITIAL_FORMS": 0,
            "stock-0-location": self.shelf.pk, "stock-0-quantity": -1})
        self.assertContains(page, "greater than or equal to 0")
        self.assertFalse(Item.objects.exists())

    def edit(self, item, **changes):
        data = {"name": item.name, "category": item.category.pk, "model": item.product_id, "unit": item.unit,
                "version": item.version, "model_version": item.product.version,
                "stock-TOTAL_FORMS": 1, "stock-INITIAL_FORMS": 1, "stock-0-location": self.shelf.pk,
                "stock-0-quantity": 5, **changes}
        return self.client.post(f"/items/{item.pk}/edit/", data)

    def test_edit_moves_to_two_locations(self):
        item = self.make_item()
        self.sign_in(self.manager)
        self.edit(item, **{"stock-TOTAL_FORMS": 2, "stock-1-location": self.box.pk, "stock-1-quantity": 7})
        self.assertEqual({s.location: s.quantity for s in item.stock.all()}, {self.shelf: 5, self.box: 7})
        self.assertEqual(Item.objects.with_totals().get().total, 12)

    def test_conflicting_edits_are_caught(self):
        item = self.make_item()
        self.sign_in(self.manager)
        services.update_item(CLI, item, notes="Someone else was here")
        page = self.edit(item, name="My name")
        self.assertContains(page, "Someone else changed this item")
        self.assertEqual(Product.objects.get().name, item.name)

    def test_quantities_never_go_below_zero(self):
        item = self.make_item(quantity=2)
        with self.assertRaises(ValidationError):
            services.adjust_stock(CLI, item, self.shelf, -3)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Stock.objects.update(quantity=-1)
        services.adjust_stock(CLI, item, self.shelf, -2)
        self.assertEqual(item.stock.get().quantity, 0)

    def test_move_keeps_the_total(self):
        item = self.make_item(quantity=5)
        services.move_stock(CLI, item, self.shelf, self.box, 2)
        self.assertEqual({s.location: s.quantity for s in item.stock.all()}, {self.shelf: 3, self.box: 2})
        with self.assertRaises(ValidationError):
            services.move_stock(CLI, item, self.shelf, self.box, 4)

    def test_archive_restore_delete(self):
        item = self.make_item()
        self.sign_in(self.admin)
        self.client.post(f"/items/{item.pk}/archive/", {"archive": "1"}, follow=True)
        self.assertNotContains(self.client.get("/items/"), item.name)
        self.assertContains(self.client.get("/items/?archived=1"), item.name)
        self.client.post(f"/items/{item.pk}/archive/", {"archive": "0"})
        self.client.post(f"/items/{item.pk}/delete/")
        self.assertFalse(Item.objects.exists())
        deleted = AuditEvent.objects.get(action="item.deleted")
        self.assertEqual(deleted.changes["stock"], ["5 at Store, Shelf A2", None])

    def test_text_is_escaped(self):
        nasty = "<script>alert(1)</script>"
        item = self.make_item(nasty, notes=nasty, description=nasty)
        services.adjust_stock(CLI, item, self.shelf, 1, note=nasty)
        self.sign_in(self.admin)
        for path in ("/", "/items/", f"/items/{item.pk}/", "/manage/audit/", f"/b/{self.shelf.pk}"):
            page = self.client.get(path)
            self.assertNotContains(page, nasty)
            self.assertContains(page, "&lt;script&gt;")


class Structure(AppTestCase):
    def test_used_entries_cannot_be_deleted_or_archived(self):
        self.make_item()
        for entry in (self.category, self.shelf):
            for call in (services.delete_entry, lambda a, e: services.set_entry_archived(a, e, True)):
                with self.assertRaises(ValidationError):
                    call(CLI, entry)
        self.assertFalse(AuditEvent.objects.filter(action__endswith=".deleted").exists())

    def test_deleting_a_group_leaves_its_items(self):
        item = self.make_item(groups=[self.group])
        services.delete_entry(CLI, self.group)
        self.assertEqual((item.groups.count(), Item.objects.count()), (0, 1))
        self.assertEqual(AuditEvent.objects.first().changes["items"], [1, None])

    def test_an_empty_category_can_be_deleted(self):
        category = services.save_entry(CLI, Category, name="Tools", icon="wrench", colour="red")
        services.delete_entry(CLI, category)
        self.assertFalse(Category.objects.filter(name="Tools").exists())

    def test_names_are_unique_whatever_the_case(self):
        for model, values in ((Category, {"name": "SWITCHES"}), (Group, {"name": "SPARES"}),
                              (Location, {"room": "store", "spot": "SHELF A2"})):
            with self.assertRaises(ValidationError):
                services.save_entry(CLI, model, **values)

    def test_category_form(self):
        self.sign_in(self.admin)
        data = {"icon": "wrench", "colour": "red", "tracking": "pieces", "serial_numbers": "required",
                **{f"need_{n}": "optional" for n in ("description", "manufacturer", "model_number", "part_number")},
                "own-TOTAL_FORMS": 1, "own-INITIAL_FORMS": 0, "own-0-label": "IMEI", "own-0-kind": "text",
                "own-0-required": "on"}
        self.client.post("/manage/categories/new/", {**data, "name": "Phones"})
        phones = Category.objects.get(name="Phones", icon="wrench")
        self.assertEqual((phones.serial_numbers, phones.fields.get().label), ("required", "IMEI"))
        page = self.client.get(f"/manage/categories/{phones.pk}/")
        self.assertContains(page, 'value="IMEI"')
        page = self.client.post("/manage/categories/new/", {**data, "name": "switches"})
        self.assertContains(page, "There is already a category with this name.")


class Search(AppTestCase):
    def setUp(self):
        self.item = self.make_item("Catalyst 9200", manufacturer="Cisco", model_number="C9200-24T", part_number="PN-77",
                                   low_stock_at=5, groups=[self.group])
        self.other = self.make_item("Printer paper", 0, location=self.box, unit="reams",
                                    category=Category.objects.get(name="Stationery"))

    def test_every_field(self):
        for text in ("catalyst", "CISCO", "9200-24", "pn-77", "switches", "spares catalyst", "shelf a2", "cisco store"):
            self.assertIn(self.item, find_items(text=text), text)
        self.assertNotIn(self.item, find_items(text="cisco paper"))

    def test_filters(self):
        self.assertEqual([*find_items(category=self.category.pk)], [self.item])
        self.assertEqual([*find_items(location=self.box.pk)], [self.other])
        self.assertEqual(find_items(room="Store").count(), 2)
        self.assertEqual([*find_items(stock="low")], [self.item])
        self.assertEqual([*find_items(stock="out")], [self.other])
        self.assertEqual([*find_items(stock="in")], [self.item])

    def test_location_filter_keeps_the_full_total(self):
        services.adjust_stock(CLI, self.item, self.box, 4)
        self.assertEqual(find_items(location=self.box.pk, text="cisco").get().total, 9)

    def test_sorting(self):
        self.assertEqual(sort_models(find_models(), "-quantity").first(), self.item.product)
        self.assertEqual(sort_models(find_models(), "quantity").first(), self.other.product)
        self.assertEqual(sort_models(find_models(), "-name").first(), self.other.product)

    def test_odd_input_is_harmless(self):
        self.sign_in(self.viewer)
        for query in ("q=%27%3B%20DROP%20TABLE--", "q=%25_%5C", "category=abc", "location=room:", "location=99999999999999",
                      "page=zzz", "sort=password", "stock=x", "group=%D9%A1", "model=x", "serial=x", "brand=%25_"):
            self.assertEqual(self.client.get(f"/items/?{query}").status_code, 200, query)
        self.assertEqual(self.client.get("/items/?q=%00").status_code, 400)
        self.sign_in(self.standard, self.client_class()).post(
            f"/b/{self.box.pk}/do/put", {"name": "nul\0l", "amount": 1})
        self.assertTrue(Product.objects.filter(name="null").exists())

    def test_pages(self):
        for n in range(30):
            self.make_item(f"Item {n:02}")
        self.sign_in(self.viewer)
        self.assertContains(self.client.get("/items/"), "Page 1 of 2")
        self.assertContains(self.client.get("/items/?page=2"), "Previous")

    def test_number_shortcut_opens_the_box(self):
        self.sign_in(self.viewer)
        self.assertRedirects(self.client.get("/items/", {"q": f"#{self.box.pk}"}), f"/b/{self.box.pk}")


class Uploads(AppTestCase):
    def setUp(self):
        self.item = self.make_item()
        self.sign_in(self.manager)

    def upload(self, name, data):
        self.client.post(f"/items/{self.item.pk}/files/", {"file": SimpleUploadedFile(name, data)})
        return Attachment.objects.first()

    @staticmethod
    def jpeg(**kwargs):
        out = io.BytesIO()
        Image.new("RGB", (3000, 1500), "red").save(out, "JPEG", **kwargs)
        return out.getvalue()

    def test_photo_is_reencoded_without_metadata(self):
        exif = Image.Exif()
        exif[0x010E] = "SECRET-PLACE"
        saved = self.upload("me.jpg", self.jpeg(exif=exif) + b"<?php evil ?>")
        data = saved.file.read()
        self.assertNotIn(b"SECRET-PLACE", data)
        self.assertNotIn(b"php", data)
        self.assertEqual(Image.open(io.BytesIO(data)).size, (2000, 1000))

    def test_disguised_files_are_refused(self):
        for name, data in (("a.jpg", b"<script>1</script>"), ("a.png", b"\x89PNG broken"), ("a.svg", b"<svg onload=x>"),
                           ("a.pdf", b"MZ\x90"), ("a.gif", b"GIF89a")):
            self.assertIsNone(self.upload(name, data), name)

    def test_files_need_a_session_and_are_sandboxed(self):
        saved = self.upload("manual.pdf", b"%PDF-1.7 text")
        response = self.client.get(f"/files/{saved.pk}/")
        self.assertIn("attachment", response["Content-Disposition"])
        self.assertIn("sandbox", response["Content-Security-Policy"])
        self.assertEqual(self.client_class().get(f"/files/{saved.pk}/").status_code, 302)

    def test_too_large(self):
        with self.settings(MAX_UPLOAD_MB=0):
            self.assertIsNone(self.upload("a.pdf", b"%PDF-1.7"))


class Csv(AppTestCase):
    HEAD = "name,category,groups,quantity,room,spot,notes\n"

    def test_round_trip(self):
        self.make_item("=cmd()", 4, notes="line one\nline two, with comma", manufacturer="شركة")
        self.make_item("Two places", 1)
        services.adjust_stock(CLI, Item.objects.get(product__name="Two places"), self.box, 2)
        out = io.StringIO()
        csv_io.export_csv(CLI, out)
        self.assertIn("'=cmd()", out.getvalue())
        result = csv_io.import_csv(CLI, out.getvalue())
        self.assertEqual(result, {"rows": 3, "created": 0, "updated": 0, "unchanged": 3})
        for item in Item.objects.all():
            services.delete_item(CLI, item)
        csv_io.import_csv(CLI, out.getvalue())
        self.assertEqual(Item.objects.get(product__name="=cmd()").manufacturer, "شركة")
        self.assertEqual(Item.objects.with_totals().get(product__name="Two places").total, 3)

    def test_all_or_nothing_with_row_numbers(self):
        text = self.HEAD + "Good,Switches,Spares,1,Store,Shelf A2,\nBad,Switches,Spares,many,Store,Shelf A2,\n" \
                           "Lost,Switches,,1,Nowhere,,\n"
        with self.assertRaises(ValidationError) as caught:
            csv_io.import_csv(CLI, text)
        self.assertIn("Row 3: quantity: “many” is not a whole number.", caught.exception.messages)
        self.assertIn("Row 4", caught.exception.messages[1])
        self.assertFalse(Item.objects.exists())

    def test_create_missing_and_semicolons(self):
        text = (self.HEAD + "Drill,Tools,Power,1,Workshop,Wall,\nSaw,Tools,Power,2,Workshop,Wall,\n").replace(",", ";")
        self.assertEqual(csv_io.import_csv(CLI, text, dry_run=True, create_missing=True)["created"], 2)
        self.assertFalse(Category.objects.filter(name="Tools").exists())
        csv_io.import_csv(CLI, text, create_missing=True)
        self.assertEqual(Item.objects.filter(groups__name="Power").count(), 2)

    def test_import_cannot_create_categories_without_that_permission(self):
        self.sign_in(self.make_user("importer", "view-only", extra=["inventory.import", "items.add"]))
        file = SimpleUploadedFile("x.csv", (self.HEAD + "Drill,Tools,Power,1,Workshop,,\n").encode())
        page = self.client.post("/items/import/", {"file": file, "create_missing": "on"})
        self.assertContains(page, "exist yet")
        self.assertFalse(Category.objects.filter(name="Tools").exists())

    def test_excel_files_get_a_helpful_answer(self):
        with self.assertRaisesMessage(ValidationError, "Save As"):
            csv_io.read_text(b"PK\x03\x04")

    def test_export_follows_the_filters(self):
        self.make_item("Shown")
        self.make_item("Hidden", location=self.box)
        self.sign_in(self.manager)
        text = self.client.get(f"/items/export/?location={self.shelf.pk}").content.decode("utf-8-sig")
        self.assertIn("Shown", text)
        self.assertNotIn("Hidden", text)


class Scanning(AppTestCase):
    def setUp(self):
        self.sign_in(self.standard)
        self.at = f"/b/{self.box.pk}"

    def test_boxes_name_themselves(self):
        self.assertEqual(str(self.box), f"Store, Box {self.box.pk}")
        made = services.add_numbered(CLI, "drawer", "Desk", 3)
        self.assertEqual([m.spot for m in made], [f"Drawer {m.pk}" for m in made])

    def test_scan_opens_after_signing_in(self):
        client = self.client_class()
        self.assertRedirects(client.get(self.at), f"/login/?next={self.at}")

    def test_put_take_check_by_a_standard_user(self):
        item = self.make_item(category=self.counted())
        self.client.post(f"{self.at}/do/put", {"item": item.pk, "amount": 3})
        self.client.post(f"{self.at}/do/take", {"item": item.pk, "amount": 1})
        self.assertEqual(Stock.objects.get(location=self.box).quantity, 2)
        self.client.post(f"{self.at}/do/take", {"item": item.pk, "amount": 9})
        self.assertEqual(Stock.objects.get(location=self.box).quantity, 2)
        self.client.post(f"{self.at}/do/check", {f"count_{item.pk}": 1, f"was_{item.pk}": 2})
        self.box.refresh_from_db()
        self.assertEqual((Stock.objects.get(location=self.box).quantity, self.box.checked_by), (1, self.standard))
        self.assertEqual(list(AuditEvent.objects.filter(actor=self.standard).exclude(action__startswith="login")
                              .values_list("action", flat=True)),
                         ["location.checked", "item.quantity", "item.taken", "item.put"])

    def test_check_notices_a_change_made_meanwhile(self):
        item = self.make_item(location=self.box, quantity=5)
        page = self.client.post(f"{self.at}/do/check", {f"count_{item.pk}": 4, f"was_{item.pk}": 6}, follow=True)
        self.assertContains(page, "Count it again")
        self.assertEqual(Stock.objects.get().quantity, 5)

    def test_unknown_thing_goes_to_unsorted(self):
        out = io.BytesIO()
        Image.new("RGB", (20, 20)).save(out, "PNG")
        self.client.post(f"{self.at}/do/put", {
            "name": "Mystery adapter", "amount": 2, "photo": SimpleUploadedFile("p.png", out.getvalue())})
        item = Item.objects.get()
        self.assertEqual((item.groups.get().name, item.stock.get().quantity, item.attachments.count()), ("Unsorted", 2, 1))
        self.client.post(f"{self.at}/do/put", {"name": "Another", "amount": 1})
        self.assertEqual(Group.objects.filter(name="Unsorted").count(), 1)
        client = self.sign_in(self.manager, self.client_class())
        self.assertContains(client.get("/"), "2 new items")

    def test_live_suggestions_and_bad_numbers(self):
        item = self.make_item("Patch cable")
        page = self.client.get(f"{self.at}/put?part=1&q=patch")
        self.assertContains(page, "Patch cable")
        self.assertNotContains(page, "<html")
        for amount in ("0", "-1", "1.5", "", "1e3", "٣", "9" * 30):
            self.client.post(f"{self.at}/do/put", {"item": item.pk, "amount": amount})
        self.assertFalse(Stock.objects.filter(location=self.box).exists())

    def test_archived_box_accepts_nothing(self):
        services.set_entry_archived(CLI, self.box, True)
        self.client.post(f"{self.at}/do/put", {"name": "Thing", "amount": 1})
        self.assertFalse(Item.objects.exists())

    def test_adding_boxes_leads_to_their_labels(self):
        client = self.sign_in(self.admin, self.client_class())
        page = client.post("/manage/locations/new/", {"count": 4, "kind": "box", "to": "room=Store&cabinet="}, follow=True)
        labels = client.post("/manage/locations/together/", {"do": "labels", "n": page.context["done"]["labels"]}, follow=True)
        self.assertContains(labels, "4 labels")


class Audit(AppTestCase):
    def test_before_and_after(self):
        item = self.make_item()
        services.adjust_stock(Actor.web(self.manager, "10.0.0.9"), item, self.shelf, -2, note="Job 12")
        event = AuditEvent.objects.first()
        self.assertEqual((event.actor, event.ip, event.note, event.object_id), (self.manager, "10.0.0.9", "Job 12", item.pk))
        self.assertEqual(event.changes, {"Store, Shelf A2": [5, 3]})

    def test_the_database_refuses_changes(self):
        self.make_item()
        with connection.cursor() as cursor:
            cursor.execute("SET CONSTRAINTS ALL IMMEDIATE")  # otherwise TRUNCATE fails for another reason
        for sql in ("UPDATE audit_auditevent SET note = 'x'", "DELETE FROM audit_auditevent",
                    "TRUNCATE audit_auditevent"):
            with self.assertRaisesMessage(DatabaseError, "append-only"), transaction.atomic(), \
                    connection.cursor() as cursor:
                cursor.execute(sql)

    def test_failed_change_leaves_no_entry(self):
        count = AuditEvent.objects.count()
        with self.assertRaises(ValidationError):
            services.create_item(CLI, name="x", category=self.category)
        self.assertEqual(AuditEvent.objects.count(), count)

    def test_filters(self):
        self.make_item()
        self.sign_in(self.admin)
        for query in ("", "?area=item", "?q=catalyst", "?from=2020-01-01&to=2090-01-01", "?from=nonsense&to=2020-13-45",
                      "?part=nonsense&area=nonsense&who=nonsense&page=999"):
            self.assertEqual(self.client.get(f"/manage/audit/{query}").status_code, 200, query)
        self.assertNotContains(self.client.get("/manage/audit/?area=user"), "Added item")

    def test_every_action_has_a_section(self):
        """A new action needs a kind in audit/sections.py, or it is only found under Everything."""
        self.assertEqual([action for action in ACTIONS if not section_of(action)], [])

    def test_sections_and_who(self):
        item = self.make_item()
        services.take(Actor.web(self.standard, "10.0.0.7"), item, self.shelf, 1, holder=self.standard, reason="Testing")
        self.sign_in(self.admin)
        everything = self.client.get("/manage/audit/")
        counts = {section["key"]: section["count"] for section in everything.context["sections"]}
        self.assertEqual(everything.context["total"], AuditEvent.objects.count())
        self.assertEqual(sum(counts.values()), everything.context["total"])
        self.assertContains(everything, "Today, ")

        def actions(query):
            return {event.action for event in self.client.get(f"/manage/audit/{query}").context["page"]}

        self.assertEqual(actions("?part=loans"), {"item.taken"})
        self.assertEqual(actions("?part=items&area=item"), {"item.created"})
        self.assertEqual(actions("?part=items&area=login"), actions("?part=items"))  # a kind of another section
        self.assertEqual(actions("?area=login"), {"login.success"})  # an address from before the sections
        self.assertEqual(actions(f"?who={self.standard.pk}"), {"item.taken"})
        self.assertNotIn("item.taken", actions("?who=server"))
        page = self.client.get(f"/manage/audit/?part=system&who={self.standard.pk}")
        self.assertContains(page, "In the whole log, 1 entry matches.")

    def test_days_are_apart(self):
        now = timezone.now()
        for days in (0, 1, 40):  # the log refuses changes, so the date is set while adding
            with patch("django.utils.timezone.now", return_value=now - timedelta(days=days)):
                AuditEvent.objects.create(actor_name=f"day {days}", source="system", action="logout")
        self.sign_in(self.admin)
        days = self.client.get("/manage/audit/?q=day ").context["days"]
        self.assertEqual([word for _, word, _ in days], ["Today", "Yesterday", ""])

    def test_long_changes_are_folded(self):
        AuditEvent.objects.create(actor_name="x", source="system", action="product.setup",
                                  changes={f"field {n}": [None, f"value {n}"] for n in range(6)})
        self.sign_in(self.admin)
        page = self.client.get("/manage/audit/")
        self.assertContains(page, "<summary>3 more</summary>")
        for n in range(6):
            self.assertContains(page, f"value {n}", count=1)

    def test_a_deleted_group_does_not_break_the_page(self):
        """Its entry has a change called "items", which a template takes for the method of the dictionary."""
        self.make_item(groups=[self.group])
        services.delete_entry(CLI, self.group)
        self.sign_in(self.admin)
        page = self.client.get("/manage/audit/")
        self.assertContains(page, "Deleted group")
        self.assertContains(page, '<span class="quiet">items</span> <del dir="auto">1</del>')

    def test_an_entry_of_another_form_is_still_shown(self):
        for changes, shown in (({"a": 1}, [("a", None, 1)]), ({"a": [1, 2, 3]}, [("a", None, [1, 2, 3])]),
                               ({"a": ["", None]}, []), ("text", [("changes", None, "text")]), ({}, [])):
            event = AuditEvent.objects.create(actor_name="Older version", source="system", action="gone.action",
                                              changes=changes)
            self.assertEqual(event.deltas, shown)
        self.sign_in(self.admin)
        self.assertContains(self.client.get("/manage/audit/"), "gone.action")


class Concurrency(KeepsAuditTrigger, TransactionTestCase):
    """Real parallel transactions, each on its own connection."""

    def test_parallel_takes_never_oversell(self):
        category = services.save_entry(CLI, Category, name="Parallel")
        shelf = services.save_entry(CLI, Location, room="Room")
        item = services.create_item(CLI, name="Cable", category=category, stock=[(shelf, 5)])
        outcomes = []

        def take():
            try:
                services.adjust_stock(CLI, item, shelf, -1)
                outcomes.append("ok")
            except ValidationError:
                outcomes.append("refused")
            finally:
                connections.close_all()

        threads = [threading.Thread(target=take) for _ in range(12)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual((outcomes.count("ok"), outcomes.count("refused")), (5, 7))
        self.assertEqual(item.stock.get().quantity, 0)
