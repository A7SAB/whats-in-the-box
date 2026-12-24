"""Serial numbers as a category setting, making things from inside the item form, and looking without an account."""
from importlib import import_module
from unittest import mock

from django.apps import apps
from django.core.exceptions import ValidationError

from accounts.models import User
from core.models import SiteSettings
from inventory import csv_io, services
from inventory.models import Category, Group, Item, ItemType, Location

from .helpers import CLI, PASSWORD, AppTestCase


class CategoryDecides(AppTestCase):
    def setUp(self):
        self.tracked = services.save_entry(CLI, Category, name="Tracked", serial_numbers="required")

    def add(self, serial="", quantity=1, category=None):
        return self.make_item("Thing", quantity, group=(category or self.tracked).groups.get(), serial_number=serial)

    def test_new_categories_do_not_ask(self):
        plain = services.save_entry(CLI, Category, name="Plain")
        self.assertEqual(plain.serial_numbers, "hidden")
        self.assertEqual(self.add(category=plain, quantity=50).rules()["serial_number"], "hidden")
        self.assertFalse(Category.objects.filter(serial_numbers="required").exclude(pk=self.tracked.pk).exists())

    def test_required_means_one_record_per_piece(self):
        for serial, quantity in (("", 1), ("A", 2)):
            with self.assertRaises(ValidationError):
                self.add(serial, quantity)
        self.add("A")
        with self.assertRaisesMessage(ValidationError, "already recorded"):
            self.add("a")

    def test_moving_into_a_tracked_category(self):
        plain = services.save_entry(CLI, Category, name="Plain")
        many, one = self.add(category=plain, quantity=5), self.add("S1", category=plain)
        with self.assertRaises(ValidationError):
            services.update_item(CLI, many, group=self.tracked.groups.get(), serial_number="S2")
        services.update_item(CLI, one, group=self.tracked.groups.get())
        with self.assertRaises(ValidationError):  # nor by moving the whole group
            services.save_entry(CLI, Group, plain.groups.get(), category=self.tracked, name="Moved")

    def test_switching_it_on_later_checks_what_is_there(self):
        plain = services.save_entry(CLI, Category, name="Plain")
        item = self.add(category=plain, quantity=2)
        services.lend(CLI, item, self.shelf, 1, "Khalid")  # one here, one out: still two pieces
        with self.assertRaisesMessage(ValidationError, "more than 1 piece"):
            services.save_entry(CLI, Category, plain, serial_numbers="required")
        services.give_back(CLI, item.loans.get())
        services.adjust_stock(CLI, item, self.shelf, -1)
        with self.assertRaisesMessage(ValidationError, "no serial number"):
            services.save_entry(CLI, Category, plain, serial_numbers="required")
        self.add("S9")
        services.update_item(CLI, item, serial_number="s9")
        with self.assertRaises(ValidationError):  # taken by an item in another tracked category
            services.save_entry(CLI, Category, plain, serial_numbers="required")
        services.update_item(CLI, item, serial_number="S10")
        services.save_entry(CLI, Category, plain, serial_numbers="required")

    def test_scanned_in_things_never_need_one(self):
        for category in Category.objects.all():
            services.save_entry(CLI, Category, category, serial_numbers="required")
        item = services.put_in_new(CLI, self.box, "Mystery", 3)
        self.assertEqual(item.group.category.serial_numbers, "hidden")

    def test_a_spreadsheet_without_serial_numbers_can_be_imported(self):
        csv_io.import_csv(CLI, "name,category,quantity,room,spot\nCatalyst 9200,Switches,2,Store,Shelf A2\n")
        self.assertEqual(Item.objects.with_totals().get().total, 2)

    def test_a_strict_type_and_a_relaxed_category_contradict(self):
        strict = services.save_type(CLI, name="Laptop", one_of_a_kind=True)
        with self.assertRaisesMessage(ValidationError, "always needs a serial number"):
            services.save_entry(CLI, Category, name="L", serial_numbers="hidden", default_type=strict)

    def test_upgrade_keeps_what_worked(self):
        device = ItemType.objects.get(name="Device")
        ItemType.objects.filter(pk=device.pk).update(one_of_a_kind=True, need_serial_number="required")
        good, mixed = (services.save_entry(CLI, Category, name=n) for n in ("Good", "Mixed"))
        self.add("S1", category=good)
        self.add(category=mixed, quantity=4)
        Category.objects.filter(pk__in=[good.pk, mixed.pk]).update(default_type=device)
        codes = set(Location.objects.values_list("code", flat=True))
        import_module("inventory.migrations.0007_fill_codes_and_serial_rules").fill(apps, None)
        rules = dict(Category.objects.values_list("name", "serial_numbers"))
        self.assertEqual((rules["Good"], rules["Mixed"], rules["Stationery"]), ("required", "optional", "hidden"))
        self.assertFalse(ItemType.objects.get(pk=device.pk).one_of_a_kind)
        self.assertTrue(codes.isdisjoint(Location.objects.values_list("code", flat=True)))


class MakingThingsOnTheWay(AppTestCase):
    def post(self, user=None, **data):
        client = self.sign_in(user or self.standard, self.client_class())
        return client.post("/items/new/", {
            "name": "Thing", "category": self.category.pk, "type": ItemType.objects.get(name="General item").pk,
            "unit": "pcs", "stock-TOTAL_FORMS": 1, "stock-INITIAL_FORMS": 0, "stock-0-location": self.shelf.pk,
            "stock-0-quantity": 1, **data})

    def test_category_with_its_serial_rule(self):
        self.post(category="new", new_category="Pens", new_category_serials="hidden", **{"stock-0-quantity": 40})
        self.assertEqual(Category.objects.get(name="Pens").serial_numbers, "hidden")
        page = self.post(category="new", new_category="Radios", new_category_serials="required")
        self.assertContains(page, "Serial number is required for “Radios”")
        self.assertFalse(Category.objects.filter(name="Radios").exists(), "a mistake must not leave a category behind")
        self.post(category="new", new_category="Radios", new_category_serials="required", serial_number="R1\nR2",
                  **{"stock-0-quantity": 2})
        self.assertEqual(Item.objects.filter(group__category__name="Radios").count(), 2)

    def test_group_and_location(self):
        self.post(group="new", new_group="Core", **{
            "stock-0-location": "new", "stock-0-new_room": "Roof", "stock-0-new_spot": "Rack 1"})
        item = Item.objects.get()
        self.assertEqual((str(item.group), str(item.stock.get().location)), ("Switches / Core", "Roof, Rack 1"))
        self.post(group="new", new_group="core", **{
            "stock-0-location": "new", "stock-0-new_room": "roof", "stock-0-new_spot": "rack 1"})
        self.assertEqual(Group.objects.filter(name__iexact="core").count(), 1)
        self.assertEqual(Location.objects.filter(room__iexact="roof").count(), 1)

    def test_missing_names_are_pointed_out(self):
        page = self.post(group="new", **{"stock-0-location": "new"})
        self.assertContains(page, "Give the new group a name")
        self.assertContains(page, "Say which room or cabinet")
        self.assertFalse(Item.objects.exists())

    def test_only_with_the_permission(self):
        adder = self.make_user("adder", "view-only", extra=["items.add"])
        page = self.sign_in(adder, self.client_class()).get("/items/new/")
        for text in ("+ New location", "+ New group", "New category"):
            self.assertNotContains(page, text)
        self.post(adder, group="new", new_group="Core")
        self.post(adder, **{"stock-0-location": "new", "stock-0-new_room": "Roof"})
        self.assertFalse(Item.objects.exists() or Location.objects.filter(room="Roof").exists())

    def test_edit_can_make_a_location_too(self):
        item = self.make_item()
        client = self.sign_in(self.standard, self.client_class())
        client.post(f"/items/{item.pk}/edit/", {
            "name": item.name, "category": self.category.pk, "group": item.group_id, "type": item.type_id, "unit": "pcs",
            "version": item.version, "stock-TOTAL_FORMS": 1, "stock-INITIAL_FORMS": 1, "stock-0-location": "new",
            "stock-0-new_room": "Roof", "stock-0-quantity": 5})
        self.assertEqual(str(item.stock.get().location), "Roof")

    def test_from_a_scanned_box(self):
        client = self.sign_in(self.standard, self.client_class())
        page = client.get(f"/b/{self.box.pk}/put?q=Radio")
        self.assertContains(page, f"/items/new/?name=Radio&amp;place={self.box.pk}")
        page = client.get(f"/items/new/?name=Radio&place={self.box.pk}")
        self.assertContains(page, 'value="Radio"')
        self.assertContains(page, f'<option value="{self.box.pk}" selected>')


class LookingWithoutAnAccount(AppTestCase):
    def setUp(self):
        self.item = self.make_item("Patch cable", 7, location=self.box, manufacturer="Panduit", serial_number="SECRET-1",
                                   notes="private note")
        self.address = f"/b/{self.box.pk}-{self.box.code}"

    def test_shows_names_and_quantities_and_nothing_else(self):
        page = self.client.get(self.address)
        self.assertContains(page, "Patch cable")
        self.assertContains(page, "7")
        for hidden in ("SECRET-1", "Panduit", "private note", "/items/", "Catalogue", "csrfmiddlewaretoken"):
            self.assertNotContains(page, hidden)

    def test_doing_anything_needs_an_account(self):
        for action in ("put", "take", "check"):
            self.assertRedirects(self.client.get(f"/b/{self.box.pk}/{action}"), f"/login/?next=/b/{self.box.pk}/{action}")
            response = self.client.post(f"/b/{self.box.pk}/do/{action}", {"item": self.item.pk, "amount": 1})
            self.assertTrue(response.url.startswith("/login/"))
        self.assertEqual(self.item.stock.get().quantity, 7)
        response = self.client.post("/login/", {"username": "standard", "password": PASSWORD,
                                                "next": f"/b/{self.box.pk}/take"})
        self.assertRedirects(response, f"/b/{self.box.pk}/take")

    def test_numbers_cannot_be_tried_out(self):
        other = self.shelf
        for path in (f"/b/{self.box.pk}", f"/b/{self.box.pk}-AAAAAAAAAA", f"/b/{other.pk}-{self.box.code}", "/b/9999-AAAA"):
            response = self.client.get(path, follow=True)
            self.assertNotContains(response, "Patch cable")
            self.assertTrue(response.redirect_chain[-1][0].startswith("/login/"), path)

    def test_signed_in_people_get_the_full_page(self):
        self.sign_in(self.standard)
        self.assertRedirects(self.client.get(self.address), f"/b/{self.box.pk}")

    def test_a_remembered_phone_goes_straight_to_the_buttons(self):
        self.sign_in(self.standard, remember="on")
        self.client.cookies.pop("sessionid", None)
        self.assertContains(self.client.get(self.address, follow=True), "What do you want to do?")

    def test_can_be_switched_off(self):
        SiteSettings.load()
        SiteSettings.objects.update(public_labels=False)
        self.assertTrue(self.client.get(self.address, follow=True).redirect_chain[-1][0].startswith("/login/"))

    def test_archived_places_are_not_shown(self):
        Location.objects.filter(pk=self.box.pk).update(is_archived=True)
        self.assertNotContains(self.client.get(self.address, follow=True), "Patch cable")

    def test_labels_page_warns_about_addresses_that_change(self):
        self.sign_in(self.admin)
        for host, warned in (("192.168.1.20", True), ("localhost", True), ("inventory.lan", False)):
            with self.settings(SITE_HOST=host):
                page = self.client.get(f"/labels/?n={self.box.pk}")
                self.assertEqual("every printed label stops working" in page.content.decode(), warned, host)

    def test_first_visit_explains_that_there_is_no_default_account(self):
        self.assertNotContains(self.client.get("/login/"), "create-admin")
        with mock.patch.object(User.objects.__class__, "exists", return_value=False, create=True):
            self.assertContains(self.client.get("/login/"), "there is no default password")
