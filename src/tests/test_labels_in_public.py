"""Looking without an account, and what the label page says."""
from unittest import mock

from accounts.models import User
from core.models import SiteSettings
from documents.services import _item_label
from inventory import services
from inventory.models import Loan, Location

from .helpers import CLI, PASSWORD, AppTestCase


class LookingWithoutAnAccount(AppTestCase):
    def setUp(self):
        self.item = self.make_item("Patch cable", 7, location=self.box, manufacturer="Panduit",
                                   serial_number="SECRET-1", piece=False, notes="private note")
        self.address = f"/b/{self.box.pk}-{self.box.code}"

    def test_shows_names_and_quantities_and_nothing_else(self):
        page = self.client.get(self.address)
        self.assertContains(page, "Patch cable")
        self.assertContains(page, "7")
        for hidden in ("SECRET-1", "Panduit", "private note", "/items/", "Catalogue", "csrfmiddlewaretoken"):
            self.assertNotContains(page, hidden)

    def test_pieces_are_added_up_without_their_numbers(self):
        self.make_pieces(3, location=self.box, serials=["SECRET-2"])
        page = self.client.get(self.address)
        self.assertContains(page, "FortiGate 40F", count=1)
        self.assertNotContains(page, "#1")
        self.assertNotContains(page, "SECRET-2")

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


class AnItemWithoutAnAccount(AppTestCase):
    """What anybody sees who scans the label on a thing."""

    def setUp(self):
        self.item = services.create_item(
            CLI, name="FortiGate 40F", category=self.category, stock=[(self.shelf, 1)], serial_number="SECRET-1", piece=True,
            manufacturer="Fortinet", notes="private note", description="private words", owner_name="Khalid Harbi")
        self.address = _item_label(self.item, set())["address"]

    def test_says_what_it_is_and_no_more(self):
        page = self.client.get(self.address)
        for shown in ("FortiGate 40F #1", "Fortinet", "Switches", "Shelf A2", "Available",
                      f"/login/?next=/items/{self.item.pk}/"):
            self.assertContains(page, shown)
        for hidden in ("SECRET-1", "private", "Khalid", "Catalogue", "csrfmiddlewaretoken"):
            self.assertNotContains(page, hidden)

    def test_not_who_has_it(self):
        services.take(CLI, self.item, self.shelf, 1, holder=self.standard, person="", reason="Secret project")
        page = self.client.get(self.address)
        self.assertContains(page, "Used by someone")
        self.assertContains(page, "Shelf A2")
        for hidden in ("standard", "Secret project", "Available"):
            self.assertNotContains(page, hidden)

    def test_doing_anything_needs_an_account(self):
        for action in ("take", "take-over", "stock", "edit", "delete"):
            response = self.client.post(f"/items/{self.item.pk}/{action}/", {"who": "me", "why": "Repair"})
            self.assertTrue(response.url.startswith("/login/"), action)
        self.assertEqual(self.client.post(self.address).status_code, 405)
        self.assertFalse(Loan.objects.exists())

    def test_only_with_the_code_on_the_label(self):
        other = self.make_pieces(1)[0]
        for path in (f"/i/{self.item.pk}", f"/i/{self.item.pk}-AAAAAAAAAA", f"/i/{other.pk}-{self.item.code}", "/i/99999-AAAA"):
            response = self.client.get(path, follow=True)
            self.assertTrue(response.redirect_chain[-1][0].startswith("/login/"), path)
            self.assertNotContains(response, "FortiGate")

    def test_signed_in_people_get_the_full_page(self):
        self.sign_in(self.standard)
        self.assertRedirects(self.client.get(self.address), f"/items/{self.item.pk}/")

    def test_can_be_switched_off(self):
        SiteSettings.load()
        SiteSettings.objects.update(public_labels=False)
        self.assertTrue(self.client.get(self.address, follow=True).redirect_chain[-1][0].startswith("/login/"))

    def test_archived_things_are_not_shown(self):
        services.set_item_archived(CLI, self.item, True)
        self.assertNotContains(self.client.get(self.address, follow=True), "FortiGate")
