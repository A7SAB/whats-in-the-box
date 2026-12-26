"""Administration in the browser, start to finish."""
import tempfile
from pathlib import Path

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings

from accounts.models import Role, User
from audit.models import AuditEvent
from core.models import BackupJob
from inventory.models import Category, Group, Item, Location

from .helpers import PASSWORD, AppTestCase


class AdministrationPages(AppTestCase):
    def setUp(self):
        self.item = self.make_item()
        self.sign_in(self.admin)

    def test_every_page_opens(self):
        for path in ("/", "/items/", "/items/new/", "/items/import/", "/items/import/template/", "/items/export/",
                     f"/items/{self.item.pk}/", f"/items/{self.item.pk}/edit/", f"/items/{self.item.pk}/delete/",
                     "/appearance/", "/account/password/", "/account/two-step/", "/account/devices/", "/manage/users/",
                     "/manage/users/new/", f"/manage/users/{self.viewer.pk}/", "/manage/roles/", "/manage/roles/new/",
                     f"/manage/roles/{self.viewer.role_id}/", "/manage/categories/", "/manage/categories/new/",
                     f"/manage/categories/{self.category.pk}/", "/manage/groups/new/", f"/manage/groups/{self.group.pk}/",
                     "/manage/locations/", "/manage/locations/new/", f"/manage/locations/{self.box.pk}/",
                     "/labels/?all=1", "/loans/", "/manage/groups/",
                     f"/models/{self.item.product_id}/edit/", f"/models/{self.item.product_id}/delete/",
                     f"/models/{self.item.product_id}/serials/",
                     f"/manage/locations/{self.box.pk}/items/", "/manage/audit/", "/manage/backups/",
                     "/manage/settings/", *(f"/b/{self.box.pk}{a}" for a in ("", "/put", "/take", "/check"))):
            self.assertEqual(self.client.get(path).status_code, 200, path)
        self.assertRedirects(self.client.get("/manage/"), "/manage/users/")

    def test_user_from_start_to_finish(self):
        form = {"username": "ali", "full_name": "Ali", "email": "ALI@example.test", "role": self.viewer.role_id,
                "password": PASSWORD}
        self.client.post("/manage/users/new/", form)
        ali = User.objects.get(username="ali")
        self.assertEqual((ali.email, ali.must_change_password), ("ali@example.test", True))
        self.assertContains(self.client.post("/manage/users/new/", form), "already taken")
        self.client.post(f"/manage/users/{ali.pk}/", {**form, "role": self.manager.role_id, "extra": ["audit.view"]})
        ali = User.objects.get(pk=ali.pk)
        self.assertTrue(ali.can("items.edit") and ali.can("audit.view"))
        phone = self.client_class()
        phone.post("/login/", {"username": "ali", "password": PASSWORD})
        self.assertEqual(phone.get("/items/").url, "/account/password/")
        self.client.post(f"/manage/users/{ali.pk}/password/", {"password": "velvet-harbour-kettle-3"})
        self.assertTrue(phone.get("/items/").url.startswith("/login/"), "the old session must end")
        self.client.post(f"/manage/users/{ali.pk}/active/", {"active": "0"})
        self.assertFalse(User.objects.get(pk=ali.pk).is_active)
        self.assertEqual(list(AuditEvent.objects.filter(object_type="user", object_id=ali.pk, actor=self.admin)
                              .values_list("action", flat=True)),
                         ["user.deactivated", "user.password_reset", "user.permissions", "user.created"])

    def test_role_from_start_to_finish(self):
        self.client.post("/manage/roles/new/", {"name": "Auditor", "capabilities": ["audit.view"]})
        role = Role.objects.get(name="Auditor")
        self.client.post(f"/manage/roles/{role.pk}/", {"name": "Auditor", "capabilities": ["audit.view", "backups.manage"]})
        self.assertEqual(Role.objects.get(pk=role.pk).codes, {"audit.view", "backups.manage"})
        self.client.post(f"/manage/roles/{role.pk}/delete/")
        self.client.post(f"/manage/roles/{self.viewer.role_id}/delete/")
        self.assertFalse(Role.objects.filter(pk=role.pk).exists())
        self.assertTrue(Role.objects.filter(pk=self.viewer.role_id).exists(), "built-in roles stay")

    def test_groups_and_locations(self):
        self.client.post("/manage/groups/new/", {"name": "Core"})
        group = Group.objects.get(name="Core")
        self.client.post(f"/manage/groups/{group.pk}/", {"name": "Core switches", "description": "For the backbone"})
        self.client.post("/manage/locations/new/", {
            "kind": "drawer", "count": "1", "to": "new", "new_room": "Desk"})
        drawer = Location.objects.get(room="Desk", kind="drawer")
        self.assertEqual(drawer.spot, f"Drawer {drawer.pk}")
        for action, gone in (("archive", False), ("restore", False), ("delete", True)):
            self.client.post(f"/manage/location/{drawer.pk}/action/", {"action": action})
            self.assertEqual(not Location.objects.filter(pk=drawer.pk).exists(), gone, action)
        self.assertEqual(self.client.post("/manage/nonsense/1/action/", {"action": "delete"}).status_code, 404)

    def test_import_and_stock_buttons(self):
        text = "name,category,quantity,room\nTape,Stationery,4,Store\n"

        def send(**extra):
            return self.client.post("/items/import/", {"file": SimpleUploadedFile("x.csv", text.encode()),
                                                       "create_missing": "on", **extra}, follow=True)

        self.assertContains(send(check="1"), "No problems found in 1 rows")
        self.assertFalse(Item.objects.filter(product__name="Tape").exists())
        self.assertContains(send(), "Imported 1 rows")
        Category.objects.filter(pk=self.category.pk).update(tracking=Category.Tracking.COUNTED)
        at = f"/items/{self.item.pk}"
        self.client.post(f"{at}/stock/", {"location": self.shelf.pk, "amount": 2, "direction": "take"})
        self.client.post(f"{at}/move/", {"location": self.shelf.pk, "target": self.box.pk, "amount": 1})
        self.assertEqual({s.location: s.quantity for s in self.item.stock.all()}, {self.shelf: 2, self.box: 1})

    def test_labels_for_ticked_places_ask_when_nothing_is_ticked(self):
        self.client.get(f"/labels/?ticked=1&n={self.box.pk}")
        page = self.client.get("/labels/?ticked=1", follow=True)  # not the box of last time
        self.assertRedirects(page, "/manage/locations/")
        self.assertContains(page, "Tick the places you want labels for first")

    def test_saving_no_serial_numbers_says_so(self):
        piece, = self.make_pieces(1)
        address = f"/models/{piece.product_id}/serials/"
        page = self.client.post(address, {f"serial_{piece.pk}": ""}, follow=True)
        self.assertRedirects(page, address)
        self.assertContains(page, "Nothing has changed.")

    def test_removed_rows_are_left_out(self):
        page = self.client.post("/items/new/", {
            "category": self.counted().pk, "name": "Cable tie", "owned": "company",
            "stock-TOTAL_FORMS": 3, "stock-INITIAL_FORMS": 0, "stock-0-location": self.shelf.pk, "stock-0-quantity": 4,
            "stock-1-DELETE": "on", "stock-2-location": self.box.pk, "stock-2-quantity": 9, "stock-2-DELETE": "on"})
        self.assertEqual(page.status_code, 302)
        added = Item.objects.get(product__name="Cable tie")
        self.assertEqual({s.location: s.quantity for s in added.stock.all()}, {self.shelf: 4})

    def test_backup_request_and_download(self):
        with tempfile.TemporaryDirectory() as folder, override_settings(BACKUP_ROOT=folder):
            self.client.post("/manage/backups/")
            self.client.post("/manage/backups/")  # a second press doesn't queue another
            self.assertEqual(BackupJob.objects.count(), 1)
            name = "inventory-20260101-020000.tar"
            Path(folder, name).write_bytes(b"data")
            response = self.client.post(f"/manage/backups/{name}/download/")
            self.assertEqual(b"".join(response.streaming_content), b"data")
            self.assertEqual(AuditEvent.objects.first().action, "backup.downloaded")
            self.assertEqual(self.client.post("/manage/backups/nope.tar/download/").status_code, 404)
