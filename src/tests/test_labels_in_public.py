"""Looking without an account, and what the label page says."""
from unittest import mock

from accounts.models import User
from core.models import SiteSettings
from inventory.models import Location

from .helpers import PASSWORD, AppTestCase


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
