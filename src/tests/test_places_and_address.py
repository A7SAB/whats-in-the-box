from io import StringIO

from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import SimpleTestCase, override_settings

from core.address import clean_host, public_url
from core.models import SiteSettings
from inventory import csv_io, services
from inventory.models import Item, Location
from inventory.places import by_room
from inventory.search import find_items

from .helpers import CLI, PASSWORD, AppTestCase


def add(room, cabinet="", spot="", kind="place"):
    return services.save_entry(CLI, Location, room=room, cabinet=cabinet, spot=spot, kind=kind)


class Levels(AppTestCase):
    def test_room_cabinet_drawer(self):
        cabinet = add("Lab", spot="Cabinet 2", kind="cabinet")
        drawer = add("Lab", "Cabinet 2", kind="drawer")
        self.assertEqual(str(drawer), f"Lab, Cabinet 2, Drawer {drawer.pk}")
        self.assertEqual((drawer.inside, drawer.short_name), ("Lab, Cabinet 2", f"Drawer {drawer.pk}"))
        self.assertEqual((cabinet.inside, cabinet.short_name, str(add("Lab"))), ("Lab", "Cabinet 2", "Lab"))

    def test_a_cabinet_is_the_same_place_however_it_is_entered(self):
        add("Lab", spot="Cabinet 2", kind="cabinet")
        with self.assertRaises(ValidationError):
            add("lab", "cabinet 2")
        self.assertEqual(add("Lab", "Cabinet 3").spot, "Cabinet 3")

    def test_renaming_takes_along_what_is_inside(self):
        lab, cabinet = add("Lab"), add("Lab", spot="Cabinet 2", kind="cabinet")
        drawer, other = add("Lab", "Cabinet 2", "Drawer 1"), add("Lab", "Cabinet 3", "Drawer 1")
        services.save_entry(CLI, Location, cabinet, spot="Tall cabinet")
        services.save_entry(CLI, Location, lab, room="Chemistry lab")
        drawer.refresh_from_db()
        other.refresh_from_db()
        self.assertEqual(str(drawer), "Chemistry lab, Tall cabinet, Drawer 1")
        self.assertEqual(str(other), "Chemistry lab, Cabinet 3, Drawer 1")
        with self.assertRaises(ValidationError):  # Cabinet 3 has a Drawer 1 as well
            cabinet.refresh_from_db()
            services.save_entry(CLI, Location, cabinet, spot="Cabinet 3")
        with self.assertRaises(ValidationError):
            services.save_entry(CLI, Location, cabinet, cabinet="Another", spot="Tall cabinet")

    def test_filter_and_search_by_cabinet(self):
        cabinet = add("Lab", spot="Cabinet 2", kind="cabinet")
        inside, elsewhere = add("Lab", "Cabinet 2", "Drawer 1"), add("Lab", spot="Bench")
        for name, place in (("Pipette", inside), ("Goggles", cabinet), ("Microscope", elsewhere)):
            self.make_item(name, location=place)
        found = find_items(room="Lab", cabinet="Cabinet 2")
        self.assertEqual(sorted(i.name for i in found), ["Goggles", "Pipette"])
        self.assertEqual(find_items(text="pipette cabinet lab").count(), 1)
        self.sign_in(self.standard)
        page = self.client.get("/items/", {"location": "room:Lab › Cabinet 2"})
        self.assertContains(page, "Pipette")
        self.assertNotContains(page, 'href="/items/{}/"'.format(Item.objects.get(product__name="Microscope").pk))
        self.assertContains(page, 'value="room:Lab › Cabinet 2" selected')

    def test_order_within_a_room(self):
        for path in (("A", "Cabinet 10", "Drawer 1"), ("A", "Cabinet 9", "Drawer 10"), ("A", "Cabinet 9", "Drawer 9"),
                     ("A", "", "Cabinet 9"), ("A", "", "Bench")):
            add(*path)
        groups = by_room(Location.objects.filter(room="A"))["A"]
        self.assertEqual([(name, [p.spot for p in places]) for name, places in groups], [
            ("", ["Bench"]), ("Cabinet 9", ["Cabinet 9", "Drawer 9", "Drawer 10"]), ("Cabinet 10", ["Drawer 1"])])

    def test_csv_there_and_back(self):
        self.make_item("Pipette", location=add("Lab", "Cabinet 2", "Drawer 1"))
        out = StringIO()
        csv_io.export_csv(CLI, out)
        self.assertIn("Lab,Cabinet 2,Drawer 1", out.getvalue())
        self.assertEqual(csv_io.import_csv(CLI, out.getvalue())["unchanged"], 1)
        csv_io.import_csv(CLI, "name,category,quantity,room,cabinet,spot\nTube,Stationery,2,Lab,Cabinet 9,\n"
                               "Tube,Stationery,3,Lab,,Cabinet 9\n", create_missing=True, dry_run=True)

    def test_new_place_with_an_item(self):
        self.sign_in(self.standard)
        self.client.post("/items/new/", {
            "category": self.category.pk, "name": "Pipette", "stock-TOTAL_FORMS": 1, "stock-INITIAL_FORMS": 0,
            "stock-0-location": "new", "stock-0-new_room": "Lab", "stock-0-new_cabinet": "Cabinet 2",
            "stock-0-new_spot": "Drawer 1", "stock-0-quantity": 2})
        self.assertEqual(str(Location.objects.get(room="Lab")), "Lab, Cabinet 2, Drawer 1")

    def test_pages_and_command_line(self):
        place = add("Lab", "Cabinet 2", "Drawer 1")
        self.sign_in(self.standard)
        self.assertContains(self.client.get("/manage/locations/"), "Cabinet 2")
        self.assertContains(self.client.get(f"/b/{place.pk}"), "Lab, Cabinet 2")
        page = self.client.get("/manage/locations/new/?room=Lab&cabinet=Cabinet+2")
        self.assertContains(page, 'data-path="Lab, Cabinet 2" checked')
        call_command("ctl", "location", "add-boxes", "--room", "Lab", "--cabinet", "Cabinet 2", "--kind", "shelf",
                     stdout=StringIO())
        call_command("ctl", "item", "add", "--name", "Tube", "--category", "Stationery", "--room", "Lab", "--cabinet",
                     "Cabinet 2", "--spot", "Drawer 1", "--quantity", "3", stdout=StringIO())
        self.assertEqual(Item.objects.get(product__name="Tube").stock.get().location, place)


class Hosts(SimpleTestCase):
    def test_cleaning(self):
        for typed, kept in ((" https://Inventory.Example.com/items/ ", "inventory.example.com"), ("", ""),
                            ("192.168.1.20", "192.168.1.20"), ("inventory", "inventory"), ("a.lan.", "a.lan")):
            self.assertEqual(clean_host(typed), kept)
        for wrong in ("two words", "a.lan:8443", "999.1.1.1", "-a.lan", "a..lan", "fe80::1", "<b>", "a.lan\nb.lan"):
            with self.assertRaises(ValidationError, msg=wrong):
                clean_host(wrong)


@override_settings(SITE_HOST="192.168.1.20", SECURE_SSL_REDIRECT=True, EXTRA_HOSTS=["testserver"], HTTPS_PORT="443")
class Address(AppTestCase):
    def save(self, **values):
        self.sign_in(self.admin)
        page = self.client.get("/manage/settings/", secure=True)
        self.assertEqual(page.status_code, 200, page.headers)
        data = {name: "" if value is None else value for name, value in page.context["form"].initial.items()
                if value is not False}
        return self.client.post("/manage/settings/", {**data, **values}, secure=True)

    def sign_in(self, user, client=None):
        (client or self.client).post("/login/", {"username": user.username, "password": PASSWORD}, secure=True)

    def test_changing_the_address_in_the_browser(self):
        self.assertEqual(public_url(), "https://192.168.1.20")
        SiteSettings.load()
        SiteSettings.objects.update(address="old.lan")
        self.save(address="https://Inventory.Example.com/")
        site = SiteSettings.load()
        self.assertEqual((site.address, site.other_addresses), ("inventory.example.com", "old.lan"))
        self.assertEqual(public_url(), "https://inventory.example.com")
        for host in ("inventory.example.com", "old.lan", "192.168.1.20"):
            self.assertEqual(self.client_class().get("/login/", secure=True, headers={"host": host}).status_code, 200,
                             host)
            self.assertEqual(self.client.get("/address-ok", {"domain": host}).status_code, 200)
        self.assertEqual(self.client.get("/address-ok", {"domain": "evil.example"}).status_code, 404)

    def test_unknown_names_lead_to_the_proper_one(self):
        SiteSettings.load()
        SiteSettings.objects.update(address="inventory.example.com")
        for host, secure in (("evil.example", True), ("evil.example", False), ("inventory.example.com", False)):
            answer = self.client.get("/b/14?x=1", secure=secure, headers={"host": host})
            self.assertEqual((answer.status_code, answer.headers["Location"]),
                             (302, "https://inventory.example.com/b/14?x=1"))
        self.assertEqual(self.client.post("/login/", secure=True, headers={"host": "evil.example"}).status_code, 400)

    def test_nonsense_is_refused(self):
        self.assertContains(self.save(address="two words"), "a name or IP address")
        self.assertEqual(SiteSettings.load().address, "")
