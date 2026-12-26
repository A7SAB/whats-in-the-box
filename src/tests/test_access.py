"""Who can reach what. Every URL in the application must be covered here."""
import re
import uuid
from importlib import import_module

from django.apps import apps
from django.core.exceptions import PermissionDenied, ValidationError
from django.urls import URLPattern, get_resolver

from accounts import services as accounts
from accounts.capabilities import ALL, EVERYDAY
from accounts.models import Capability, Role, User
from core import backups
from core.actor import Actor
from core.models import SiteSettings
from inventory import arranging, services
from inventory.models import Category, Item, Location

from .helpers import CLI, PASSWORD, AppTestCase

PUBLIC = {"place_public", "item_public", "healthz", "address_ok", "logo", "login", "login_code", "logout"}
EVERYONE = {"attention", "my_items", "place_undo", "model", "model_image", "filter_save", "filter_delete", "loans",
            "item_short", "category_image", "document", "document_page",
            "dashboard", "appearance", "switch_mode", "catalogue", "item", "attachment", "password_change",
            "two_factor", "confirm", "my_devices", "device_remove", "administration", "place", "place_action",
            "place_put", "place_take", "place_label", "place_check", "logo"}
# url name: roles that may use it, besides administrators
RESTRICTED = {
    "item_new": "sm", "item_edit": "sm", "item_adjust": "sm", "item_move": "sm", "attachment_add": "sm",
    "attachment_delete": "sm", "export": "sm", "import": "sm", "import_template": "sm", "item_archive": "sm",
    "item_delete": "sm", "categories": "sm", "category_new": "sm", "category_edit": "sm", "group_new": "sm", "group_edit": "sm",
    "locations": "sm", "location_new": "sm", "location_edit": "sm", "labels": "sm", "entry_action": "sm",
    "locations_together": "sm", "locations_undo": "sm", "location_items": "sm",
    "item_take": "sm", "item_take_over": "sm", "loan_return": "sm", "loan_pass": "sm", "loan_close": "m",
    "given": "m", "personal_things": "m", "holders_report": "m", "groups": "sm", "bulk_groups": "sm", "item_split": "sm",
    "model_edit": "sm", "model_serials": "sm", "model_archive": "sm", "model_delete": "sm", "pick": "sm",
    "version_new": "sm", "version_edit": "sm", "version_delete": "sm", "model_combine": "sm", "item_condition": "sm",
    "shopping_list": "sm", "shopping_csv": "sm", "report": "sm", "send": "sm", "sent": "sm",
    "users": "", "user_new": "", "user_edit": "", "user_active": "", "user_password": "", "user_reset_2fa": "",
    "packs": "sm", "pack_add": "sm", "pack_logos": "sm", "pack_new": "sm", "pack_share": "sm", "pack": "sm",
    "pack_download": "sm", "pack_remove": "sm",
    "model_setup": "sm", "templates": "m", "template_new": "m", "template_edit": "m", "template_action": "m",
    "template_image": "sm",
    "roles": "", "role_new": "", "role_edit": "", "role_delete": "", "audit": "m", "settings": "", "backups": "",
    "backup_download": "", "inventory_backup": "", "config_backup": "", "restore_upload": "", "restore_confirm": "",
}


def all_urls():
    for include in get_resolver().url_patterns:
        for pattern in include.url_patterns:
            assert isinstance(pattern, URLPattern)
            path = str(pattern.pattern)
            path = re.sub(r"<int:\w+>", "1", path).replace("<str:kind>", "location").replace("<str:action>", "put")
            path = path.replace("<slug:code>", "XXXXXXXXXX").replace("<slug:slug>", "university-lab")
            path = re.sub(r"<uuid:\w+>", str(uuid.uuid4()), path)
            yield pattern.name, "/" + re.sub(r"<str:\w+>", "x", path)


class EveryAddress(AppTestCase):
    def test_the_lists_above_are_complete(self):
        self.assertEqual({name for name, _ in all_urls()}, PUBLIC | EVERYONE | set(RESTRICTED))

    def test_nothing_is_visible_without_signing_in(self):
        for name, path in all_urls():
            if name not in PUBLIC:
                for method in (self.client.get, self.client.post):
                    response = method(path)
                    self.assertEqual(response.status_code, 302, path)
                    self.assertTrue(response.url.startswith("/login/"), path)

    def _blocked(self, user, letter):
        self.sign_in(user)
        for name, path in all_urls():
            if name in RESTRICTED:
                expected = letter not in RESTRICTED[name] or not letter
                for method in (self.client.get, self.client.post):
                    status = method(path).status_code
                    if expected:
                        self.assertIn(status, (403, 405), f"{user} {path}")
                    else:
                        self.assertNotEqual(status, 403, f"{user} {path}")

    def test_view_only(self):
        self._blocked(self.viewer, "v")
        item, at = self.make_item(location=self.box), f"/b/{self.box.pk}"
        for address, data in ((f"{at}/do/put", {"item": item.pk, "amount": 1}), (f"{at}/do/put", {"name": "New", "amount": 1}),
                              (f"{at}/do/take", {"item": item.pk, "amount": 1}),
                              (f"{at}/do/check", {f"count_{item.pk}": 1, f"was_{item.pk}": 5})):
            self.assertEqual(self.client.post(address, data).status_code, 403, address)
        self.assertEqual((Item.objects.count(), item.stock.get().quantity), (1, 5))
        self.assertNotContains(self.client.get(at), "What do you want to do?")

    def test_standard_user(self):
        self._blocked(self.standard, "s")

    def test_standard_users_lack_exactly_the_administrative_permissions(self):
        self.assertEqual(ALL - self.standard.capabilities,
                         {"users.manage", "roles.manage", "audit.view", "backups.manage", "settings.manage",
                          "holders.view", "holders.manage", "templates.manage"})
        self.assertFalse(self.standard.has_administrative_access)
        self.sign_in(self.standard)
        page = self.client.get("/manage/", follow=True)
        self.assertEqual(page.redirect_chain[-1][0], "/manage/categories/")
        self.assertNotContains(page, "/manage/users/")
        self.assertNotContains(page, "/manage/roles/")

    def test_inventory_manager(self):
        self._blocked(self.manager, "m")

    def test_viewers_see_no_buttons_they_cannot_use(self):
        item = self.make_item()
        self.sign_in(self.viewer)
        piece = self.make_pieces(2)[0]
        for path in ("/", "/items/", f"/items/{item.pk}/", f"/items/{piece.pk}/", f"/models/{piece.product_id}/"):
            page = self.client.get(path).content.decode()
            for word in ("/items/new/", "/manage/", "/edit/", "/archive/", "Export", "/split/", "/serials/", "data-pick"):
                self.assertNotIn(word, page)

    def test_forms_need_a_csrf_token(self):
        client = self.sign_in(self.admin, self.client_class())
        client.handler.enforce_csrf_checks = True
        self.assertEqual(client.post("/manage/locations/new/", {"room": "X"}).status_code, 403)
        self.assertFalse(Location.objects.filter(room="X").exists())


class ServicesCheckToo(AppTestCase):
    """The rules hold even if a view forgets to check."""

    def test_viewer_cannot_change_anything(self):
        actor, item = Actor.web(self.viewer), self.make_item()
        calls = [
            lambda: services.create_item(actor, name="New", category=self.category),
            lambda: services.create_product(actor, name="New", category=self.category),
            lambda: services.update_product(actor, item.product, name="Changed"),
            lambda: services.delete_product(actor, item.product),
            lambda: services.set_product_archived(actor, item.product, True),
            lambda: services.add_items(actor, item.product, stock=[(self.shelf, 1)]),
            lambda: services.change_groups(actor, [item], add=[self.group]),
            lambda: services.set_serial_numbers(actor, item.product, {item.pk: "S1"}),
            lambda: services.split_item(actor, item),
            lambda: services.update_item(actor, item, name="Changed"),
            lambda: services.update_item(actor, item, stock=[(self.shelf, 1)]),
            lambda: services.adjust_stock(actor, item, self.shelf, 1),
            lambda: services.move_stock(actor, item, self.shelf, self.box, 1),
            lambda: services.delete_item(actor, item),
            lambda: services.save_entry(actor, Category, name="X"),
            lambda: services.save_entry(actor, Location, room="X"),
            lambda: services.set_entry_archived(actor, self.box, True),
            lambda: services.delete_entry(actor, self.box),
            lambda: arranging.add_places(actor, "place", name="New"),
            lambda: arranging.change_place(actor, self.box, name="Changed"),
            lambda: arranging.move_places(actor, [self.box], "new", "New"),
            lambda: arranging.archive_places(actor, [self.box]),
            lambda: arranging.restore_place(actor, self.box),
            lambda: arranging.delete_places(actor, [self.box]),
            lambda: arranging.move_items(actor, self.shelf, {item.pk: 1}, str(self.box.pk)),
            lambda: arranging.undo(actor, {"added": [self.box.pk]}),
            lambda: accounts.create_user(actor, username="x", role=self.viewer.role, password=PASSWORD),
            lambda: accounts.set_active(actor, self.manager, False),
            lambda: backups.request_backup(actor),
        ]
        for call in calls:
            with self.assertRaises(PermissionDenied):
                call()
        item.refresh_from_db()
        self.assertEqual((item.name, item.stock.get().quantity), ("Catalyst 9200", 5))


class Escalation(AppTestCase):
    """Nobody can give away, or take over, more access than they have."""

    def setUp(self):
        self.helper = self.make_user("helper", "view-only", extra=["users.manage"])
        self.actor = Actor.web(self.helper)

    def test_user_manager_cannot_reach_administrators(self):
        for call in (lambda: accounts.reset_password(self.actor, self.admin, "velvet-harbour-kettle-3"),
                     lambda: accounts.set_active(self.actor, self.admin, False),
                     lambda: accounts.reset_two_factor(self.actor, self.admin),
                     lambda: accounts.update_user(self.actor, self.admin, email="mine@example.test"),
                     lambda: accounts.update_user(self.actor, self.viewer, role=self.admin.role),
                     lambda: accounts.create_user(self.actor, username="evil", role=self.admin.role, password=PASSWORD),
                     lambda: accounts.update_user(self.actor, self.viewer, extra=["users.manage"])):
            with self.assertRaises(PermissionDenied):
                call()

    def test_user_manager_can_do_the_job(self):
        made = accounts.create_user(self.actor, username="new", role=self.viewer.role, password=PASSWORD)
        self.assertTrue(made.must_change_password)
        accounts.set_active(self.actor, made, False)

    def test_role_manager_cannot_create_a_stronger_role(self):
        self.helper.extra_capabilities.add(Capability.objects.get(code="roles.manage"))
        actor = Actor.web(User.objects.get(pk=self.helper.pk))
        with self.assertRaises(PermissionDenied):
            accounts.save_role(actor, name="Strong", capabilities=["settings.manage"])
        with self.assertRaises(ValidationError):
            accounts.save_role(actor, role=self.helper.role, name="Mine", capabilities=["users.manage"])

    def test_nobody_changes_their_own_access(self):
        actor = Actor.web(self.admin)
        with self.assertRaises(ValidationError):
            accounts.update_user(actor, self.admin, role=self.viewer.role)
        with self.assertRaises(ValidationError):
            accounts.set_active(actor, self.admin, False)

    def test_last_administrator_is_protected(self):
        with self.assertRaises(ValidationError):
            accounts.set_active(CLI, self.admin, False)
        with self.assertRaises(ValidationError):
            accounts.update_user(CLI, self.admin, role=self.viewer.role)
        second = self.make_user("second", "administrator")
        accounts.set_active(Actor.web(second), self.admin, False)

    def test_administrator_role_is_fixed(self):
        with self.assertRaises(ValidationError):
            accounts.save_role(CLI, role=Role.objects.get(slug="administrator"), name="Admin", capabilities=[])

    def test_extra_permission_takes_effect(self):
        accounts.update_user(CLI, self.viewer, extra=["items.add"])
        self.sign_in(self.viewer)
        self.assertEqual(self.client.get("/items/new/").status_code, 200)

    def test_taking_scanning_away_from_a_role(self):
        accounts.save_role(CLI, role=self.standard.role, name="Standard User", capabilities=[])
        self.sign_in(self.standard)
        self.assertNotContains(self.client.get(f"/b/{self.box.pk}"), "What do you want to do?")
        self.assertEqual(self.client.post(f"/b/{self.box.pk}/do/put", {"name": "Thing", "amount": 1}).status_code, 403)
        self.assertFalse(Item.objects.exists())

    def test_settings_form_saves_and_is_audited(self):
        self.sign_in(self.admin)
        page = self.client.get("/manage/settings/")
        data = {k: v for k, v in page.context["form"].initial.items() if v not in (None, False)}
        self.client.post("/manage/settings/", {**data, "site_name": "Example Branch", "default_theme": "plum"})
        self.assertEqual(SiteSettings.load().site_name, "Example Branch")
        self.client.post("/logout/")
        self.assertContains(self.client.get("/login/"), 'data-theme="plum"')


class UpgradeFromFirstVersion(AppTestCase):
    def upgrade(self):
        import_module("accounts.migrations.0002_wider_standard_user").widen(apps, None)
        import_module("accounts.migrations.0003_labels_and_reports").grant(apps, None)

    def test_untouched_roles_are_widened(self):
        self.standard.role.capabilities.set(["boxes.use"])
        self.upgrade()
        self.assertEqual(Role.objects.get(slug="standard-user").codes, EVERYDAY)

    def test_label_printing_carries_over(self):
        role = accounts.save_role(CLI, name="Storekeeper", capabilities=["locations.manage", "inventory.export"])
        import_module("accounts.migrations.0003_labels_and_reports").grant(apps, None)
        self.assertEqual(Role.objects.get(pk=role.pk).codes, {"locations.manage", "inventory.export", "labels.print"})

    def test_roles_an_administrator_changed_are_left_alone(self):
        self.standard.role.capabilities.set(["boxes.use", "items.add"])
        self.upgrade()
        self.assertEqual(Role.objects.get(slug="standard-user").codes, {"boxes.use", "items.add"})
