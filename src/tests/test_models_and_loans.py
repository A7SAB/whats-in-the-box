import io
from datetime import timedelta

from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from PIL import Image

from audit.models import AuditEvent
from core.actor import Actor
from inventory import csv_io, services
from inventory.models import Category, Group, Item, ItemType, Loan, Stock
from inventory.search import find_items

from .helpers import CLI, AppTestCase


def picture(size=(900, 600), kind="JPEG"):
    out = io.BytesIO()
    Image.new("RGB", size, "teal").save(out, kind)
    return SimpleUploadedFile("photo.jpg", out.getvalue())


class TypedTestCase(AppTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.device = ItemType.objects.get(name="Device")
        cls.devices = services.save_entry(CLI, Category, name="Devices", serial_numbers="required")
        cls.laptop = services.save_type(CLI, name="Laptop", one_of_a_kind=True, need_manufacturer="required", fields=[
            {"label": "Warranty until", "kind": "date", "required": True},
            {"label": "Memory", "kind": "number", "required": False}])
        cls.warranty, cls.memory = cls.laptop.fields.all()

    def make_laptop(self, serial, **values):
        return self.make_item("ThinkPad", 1, type=self.laptop, serial_number=serial, manufacturer="Lenovo",
                              extra={self.warranty.key: "2028-03-31"}, **values)


class ObjectTypes(TypedTestCase):
    def test_serial_number_is_demanded_only_where_it_matters(self):
        self.make_item("Stapler")
        with self.assertRaises(ValidationError) as caught:
            self.make_item("Switch", 1, type=self.device, group=self.devices.groups.get())
        self.assertEqual(set(caught.exception.message_dict), {"serial_number", "manufacturer", "model_number"})

    def test_own_details_are_checked(self):
        for value, ok in (("", False), ("soon", False), ("2028-02-30", False), ("2028-02-28", True)):
            try:
                services.create_item(
                    CLI, name="Lap", group=self.group, type=self.laptop, serial_number=f"S{value}", manufacturer="X",
                    extra={self.warranty.key: value, "999": "ignored"}, stock=[(self.shelf, 1)])
                worked = True
            except ValidationError as exc:
                self.assertIn(f"x_{self.warranty.key}", exc.message_dict)
                worked = False
            self.assertEqual(worked, ok, value)
        self.assertEqual(Item.objects.get(name="Lap").extra, {self.warranty.key: "2028-02-28"})
        self.assertEqual(find_items(text="2028-02-28").count(), 1)

    def test_one_of_a_kind_means_one(self):
        item = self.make_laptop("PF-1")
        for call in (lambda: self.make_laptop("pf-1"), lambda: services.adjust_stock(CLI, item, self.shelf, 1),
                     lambda: services.update_item(CLI, item, stock=[(self.shelf, 1), (self.box, 1)]),
                     lambda: services.update_item(CLI, item, serial_number="")):
            with self.assertRaises(ValidationError):
                call()
        self.assertEqual(Stock.objects.get(item=item).quantity, 1)

    def test_scanning_it_into_a_box_moves_it(self):
        item = self.make_laptop("PF-1")
        self.sign_in(self.standard)
        self.client.post(f"/b/{self.box.pk}/do/put", {"item": item.pk, "amount": 1})
        self.assertEqual({s.location: s.quantity for s in item.stock.all()}, {self.shelf: 0, self.box: 1})

    def test_a_type_cannot_become_strict_while_items_break_the_rule(self):
        self.make_item("Many", 5)
        general = ItemType.objects.get(name="General item")
        with self.assertRaises(ValidationError):
            services.save_type(CLI, general, name="General item", one_of_a_kind=True)
        with self.assertRaises(ValidationError):
            services.delete_entry(CLI, general)

    def test_removing_a_detail_keeps_items_editable(self):
        item = self.make_laptop("PF-1")
        services.save_type(CLI, self.laptop, name="Laptop", fields=[])
        item = services.update_item(CLI, Item.objects.get(pk=item.pk), notes="ok", extra={})
        self.assertEqual(item.extra, {})

    def test_type_form(self):
        self.sign_in(self.standard)
        needs = {f"need_{n}": "optional" for n in ItemType.RULES}
        self.client.post("/manage/types/new/", {
            "name": "Phone", "one_of_a_kind": "on", **needs, "own-TOTAL_FORMS": 1, "own-INITIAL_FORMS": 0,
            "own-0-label": "IMEI", "own-0-kind": "text", "own-0-required": "on"})
        phone = ItemType.objects.get(name="Phone")
        self.assertEqual((phone.need_serial_number, phone.fields.get().label), ("required", "IMEI"))
        client = self.sign_in(self.viewer, self.client_class())
        self.assertEqual(client.get("/manage/types/").status_code, 403)

    def test_csv_round_trip_keeps_type_and_details(self):
        self.make_laptop("PF-1")
        out = io.StringIO()
        csv_io.export_csv(CLI, out)
        self.assertIn("Warranty until: 2028-03-31", out.getvalue())
        self.assertEqual(csv_io.import_csv(CLI, out.getvalue())["unchanged"], 1)
        services.delete_item(CLI, Item.objects.get())
        csv_io.import_csv(CLI, out.getvalue())
        self.assertEqual(Item.objects.get().extra, {self.warranty.key: "2028-03-31"})
        with self.assertRaisesMessage(ValidationError, "required"):
            csv_io.import_csv(CLI, "name,category,quantity,room,spot,type\nX1,Devices,1,Store,Shelf A2,Device\n")


class ItemFormWithTypes(TypedTestCase):
    def post(self, user=None, **data):
        client = self.sign_in(user or self.standard, self.client_class())
        return client.post("/items/new/", {
            "name": "ThinkPad", "category": self.category.pk, "type": self.laptop.pk, "unit": "pcs",
            "manufacturer": "Lenovo", f"x_{self.warranty.key}": "2028-03-31", "stock-TOTAL_FORMS": 1,
            "stock-INITIAL_FORMS": 0, "stock-0-location": self.shelf.pk, "stock-0-quantity": 1, **data})

    def test_new_category_with_picture_and_many_serial_numbers(self):
        self.post(category="new", new_category="Laptops", new_category_image=picture(), photo=picture(),
                  serial_number="A1\n A2 \n\nA3", **{"stock-0-quantity": 3})
        self.assertEqual(sorted(Item.objects.values_list("serial_number", flat=True)), ["A1", "A2", "A3"])
        category = Category.objects.get(name="Laptops")
        self.assertEqual((category.default_type, Group.objects.filter(category=category).count()), (self.laptop, 1))
        self.assertEqual(Image.open(category.image.open()).size, (320, 320))
        for item in Item.objects.with_totals():
            self.assertEqual((item.total, item.attachments.count()), (1, 1))
        client = self.sign_in(self.viewer, self.client_class())
        self.assertContains(client.get("/"), f"/categories/{category.pk}/picture/")
        self.assertEqual(client.get(f"/categories/{category.pk}/picture/")["Content-Type"], "image/jpeg")
        self.assertEqual(self.client_class().get(f"/categories/{category.pk}/picture/").status_code, 302)

    def test_one_bad_serial_number_adds_nothing(self):
        self.make_laptop("A2")
        page = self.post(category="new", new_category="Laptops", serial_number="A1\nA2", **{"stock-0-quantity": 2})
        self.assertContains(page, "already recorded")
        self.assertEqual(Item.objects.count(), 1)
        self.assertFalse(Category.objects.filter(name="Laptops").exists())

    def test_group_is_optional_but_must_match(self):
        self.post(serial_number="A1")
        self.assertEqual(Item.objects.get().group, self.group)
        other = Group.objects.get(category__name="Stationery")
        self.assertContains(self.post(serial_number="A2", group=other.pk), "belongs to another category")
        self.assertContains(self.post(serial_number="A2", category=""), "Choose a category")

    def test_creating_a_category_needs_the_permission(self):
        adder = self.make_user("adder", "view-only", extra=["items.add"])
        self.post(adder, category="new", new_category="Sneaky", serial_number="A1")
        self.assertFalse(Category.objects.filter(name="Sneaky").exists())

    def test_picture_must_be_a_picture(self):
        page = self.post(category="new", new_category="L", new_category_image=SimpleUploadedFile("x.jpg", b"%PDF-1.7"),
                         serial_number="A1")
        self.assertContains(page, "JPEG, PNG or WebP")

    def test_replacing_and_removing_a_picture(self):
        category = services.save_entry(CLI, Category, name="Pic", image=picture())
        first = category.image.name
        self.sign_in(self.standard)
        data = {"name": "Pic", "icon": "package", "colour": "blue", "serial_numbers": "hidden"}
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(f"/manage/categories/{category.pk}/", {**data, "image": picture(kind="PNG")})
        category.refresh_from_db()
        self.assertNotEqual(category.image.name, first)
        self.assertFalse(category.image.storage.exists(first))
        self.client.post(f"/manage/categories/{category.pk}/", {**data, "remove_image": "on"})
        category.refresh_from_db()
        self.assertFalse(category.image)

    def test_add_similar_starts_from_the_first(self):
        item = self.make_laptop("A1")
        self.sign_in(self.standard)
        page = self.client.get(f"/items/new/?like={item.pk}")
        self.assertContains(page, 'value="ThinkPad"')
        self.assertNotContains(page, "A1</textarea>")


class Lending(TypedTestCase):
    def test_lend_and_return(self):
        item = self.make_item(quantity=5)
        self.sign_in(self.standard)
        due = timezone.localdate() + timedelta(days=7)
        self.client.post(f"/items/{item.pk}/lend/", {"location": self.shelf.pk, "amount": 2, "person": "Khalid", "due": due})
        loan = Loan.objects.get()
        self.assertEqual((loan.person, loan.lent_by, item.stock.get().quantity), ("Khalid", self.standard, 3))
        self.assertEqual([*find_items(stock="lent")], [item])
        self.assertContains(self.client.get("/loans/"), "Khalid")
        self.client.post(f"/loans/{loan.pk}/return/", {"next": "loans"})
        self.client.post(f"/loans/{loan.pk}/return/", {"next": "loans"})  # pressing twice changes nothing
        self.assertEqual(item.stock.get().quantity, 5)
        self.assertEqual(list(AuditEvent.objects.filter(action__in=["item.lent", "item.returned"])
                              .values_list("action", flat=True)), ["item.returned", "item.lent"])

    def test_limits(self):
        item = self.make_item(quantity=1)
        with self.assertRaises(ValidationError):
            services.lend(CLI, item, self.shelf, 2, "Khalid")
        with self.assertRaises(ValidationError):
            services.lend(CLI, item, self.shelf, 1, "Khalid", due=timezone.localdate() - timedelta(days=1))
        with self.assertRaises(PermissionDenied):
            services.lend(Actor.web(self.viewer), item, self.shelf, 1, "Khalid")
        services.lend(CLI, item, self.shelf, 1, "Khalid")
        for call in (lambda: services.delete_item(CLI, item), lambda: services.set_item_archived(CLI, item, True)):
            with self.assertRaisesMessage(ValidationError, "Khalid still has"):
                call()

    def test_a_lent_device_is_still_the_only_one(self):
        item = self.make_laptop("A1")
        services.lend(CLI, item, self.shelf, 1, "Khalid")
        with self.assertRaises(ValidationError):
            services.adjust_stock(CLI, item, self.shelf, 1)
        services.put_in(CLI, self.box, item, 1)  # it turned up in a box, so it is back
        self.assertFalse(Loan.objects.open().exists())
        self.assertEqual(sum(s.quantity for s in item.stock.all()), 1)

    def test_overdue_shows_on_the_dashboard(self):
        item = self.make_item()
        services.lend(CLI, item, self.shelf, 1, "Khalid")
        Loan.objects.update(due=timezone.localdate() - timedelta(days=1))
        self.sign_in(self.viewer)
        self.assertContains(self.client.get("/"), "Overdue loans")
        self.assertContains(self.client.get("/loans/"), "overdue")
