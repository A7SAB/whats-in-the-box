"""The two partial backups: made, damaged, moved to another server, and restored."""
import csv
import io
import json
import re
import zipfile
from datetime import timedelta
from pathlib import Path

import pyotp
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.utils import timezone

from accounts import services as accounts
from accounts import twofactor
from accounts.models import Device, Role, User
from audit.models import AuditEvent
from core import archives
from core.actor import Actor
from core.models import RestoreJob, SiteSettings
from inventory import services
from inventory.models import Attachment, Category, Item, Loan, Location

from .helpers import CLI, PASSWORD, AppTestCase
from .test_models_and_loans import picture

PASSPHRASE = "seven boxes in the desert"


def everything():
    """The complete inventory in a form that can be compared, including numbers and dates."""
    return {**{model.__name__: list(model.objects.order_by("pk").values()) for model in archives.MODELS},
            "links": sorted(Item.groups.through.objects.values_list("item", "group"))}


class InventoryArchive(AppTestCase):
    def setUp(self):
        self.category = services.save_entry(
            CLI, Category, name="Laptops", serial_numbers="required", image=picture(),
            details=[{"label": "Warranty until", "kind": "date", "required": True}])
        self.item = services.create_item(
            Actor.web(self.manager), name="محمول ThinkPad", category=self.category, groups=[self.group],
            serial_number="PF-1", extra={self.category.fields.get().key: "2028-03-31"}, stock=[(self.shelf, 1)])
        services.add_attachment(CLI, self.item, SimpleUploadedFile("manual.pdf", b"%PDF-1.7 the manual"))
        services.update_product(CLI, self.item.product, image=picture(), usual_location=self.shelf)
        services.take(CLI, self.item, self.shelf, 1, person="Khalid", reason="Repair",
                      due=timezone.localdate() + timedelta(days=3))
        services.put_in_new(Actor.web(self.standard), self.box, "Odd thing", 2)
        services.check_contents(Actor.web(self.standard), self.box, {})
        Item.objects.update(created_at=timezone.now() - timedelta(days=400))
        self.before = everything()
        self.path = archives.export_inventory(CLI)
        self.addCleanup(lambda: self.path.unlink(missing_ok=True))

    def without_files(self, state):
        # Files get new names on disk when restored; their contents are compared separately.
        for row in state["Attachment"]:
            row.pop("file")
        for row in state["Category"] + state["Product"]:
            row["image"] = bool(row["image"])
        return state

    def test_spreadsheet_inside_is_complete(self):
        with zipfile.ZipFile(self.path) as archive:
            rows = list(csv.DictReader(io.StringIO(archive.read("inventory.csv").decode("utf-8-sig"))))
        self.assertEqual({r["name"] for r in rows}, {"محمول ThinkPad", "Odd thing"})
        self.assertIn("Warranty until: 2028-03-31", [r["extra"] for r in rows])

    def test_restore_brings_back_exactly_what_was_there(self):
        users, log = User.objects.count(), AuditEvent.objects.count()
        for loan in Loan.objects.open():
            services.give_back(CLI, loan)
        for item in Item.objects.all():
            services.delete_item(CLI, item)
        services.save_entry(CLI, Location, self.box, room="Somewhere else")
        self.make_item("Added after the backup", category=Category.objects.get(name="Switches"))
        self.assertNotEqual(everything(), self.before)

        archives.restore_inventory(CLI, self.path)
        self.assertEqual(self.without_files(everything()), self.without_files(self.before))
        self.assertEqual(Attachment.objects.get().file.read(), b"%PDF-1.7 the manual")
        self.assertTrue(Category.objects.get(name="Laptops").image.read().startswith(b"\xff\xd8"))
        self.assertEqual(User.objects.count(), users)
        self.assertGreater(AuditEvent.objects.count(), log)
        self.assertEqual(SiteSettings.load().unsorted_group.name, "Unsorted")
        # New things get new numbers, never one that is on a printed label.
        highest = max(Location.objects.values_list("pk", flat=True))
        self.assertGreater(services.save_entry(CLI, Location, room="New").pk, highest)
        self.make_item("Works afterwards", category=Category.objects.get(name="Switches"))

    def test_restoring_twice_gives_the_same(self):
        archives.restore_inventory(CLI, self.path)
        archives.restore_inventory(CLI, self.path)
        self.assertEqual(self.without_files(everything()), self.without_files(self.before))
        self.assertEqual(len({a.file.name for a in Attachment.objects.all()}), 1)

    def test_people_who_do_not_exist_here_are_left_blank(self):
        User.objects.filter(pk=self.manager.pk).update(username="renamed")
        archives.restore_inventory(CLI, self.path)
        self.assertIsNone(Item.objects.get(serial_number="PF-1").created_by)
        self.assertEqual(Item.objects.get(product__name="Odd thing").created_by, self.standard)

    def rewrite(self, change):
        with zipfile.ZipFile(self.path) as archive:
            parts = {name: archive.read(name) for name in archive.namelist()}
        change(parts)
        with zipfile.ZipFile(self.path, "w") as archive:
            for name, content in parts.items():
                archive.writestr(name, content)

    def test_damaged_or_altered_files_change_nothing(self):
        def flip(parts):
            name = next(n for n in parts if n.startswith("files/"))
            parts[name] = parts[name][:-1] + b"?"

        def alter_data(parts):
            parts["data.json"] = parts["data.json"].replace(b"PF-1", b"PF-2")

        def drop_file(parts):
            del parts[next(n for n in parts if n.startswith("files/"))]

        def newer(parts):
            manifest = json.loads(parts["manifest.json"])
            manifest["migrations"].append("9999_future")
            parts["manifest.json"] = json.dumps(manifest)

        def escape(parts):
            manifest = json.loads(parts["manifest.json"])
            manifest["files"]["../../etc/passwd"] = "x"
            parts["manifest.json"] = json.dumps(manifest)

        original = self.path.read_bytes()
        for change in (flip, alter_data, drop_file, newer, escape):
            with self.subTest(change.__name__):
                self.path.write_bytes(original)
                self.rewrite(change)
                with self.assertRaises(ValidationError):
                    archives.restore_inventory(CLI, self.path)
                self.assertEqual(everything(), self.before)
        for content in (b"", b"PK nonsense", original[:-200]):
            self.path.write_bytes(content)
            with self.assertRaises(ValidationError):
                archives.restore_inventory(CLI, self.path)
        self.assertEqual(everything(), self.before)

    def test_damage_inside_the_compressed_data(self):
        with zipfile.ZipFile(self.path) as archive:
            info = archive.getinfo("data.json")
        content = bytearray(self.path.read_bytes())
        start = info.header_offset + 30 + len(info.filename)
        content[start:start + 20] = b"\xff" * 20
        self.path.write_bytes(content)
        with self.assertRaisesMessage(ValidationError, "This is not an inventory backup, or it is damaged."):
            archives.restore_inventory(CLI, self.path)
        self.assertEqual(everything(), self.before)

    def test_only_inventory_tables_can_be_written(self):
        import hashlib

        def smuggle(parts):
            rows = json.loads(parts["data.json"])
            rows.append({"model": "accounts.user", "pk": 999, "fields": {"username": "evil"}})
            parts["data.json"] = json.dumps(rows).encode()
            manifest = json.loads(parts["manifest.json"])
            manifest["data"] = hashlib.sha256(parts["data.json"]).hexdigest()
            parts["manifest.json"] = json.dumps(manifest)

        self.rewrite(smuggle)
        with self.assertRaisesMessage(ValidationError, "unexpected data"):
            archives.restore_inventory(CLI, self.path)

    def test_a_failure_half_way_changes_nothing(self):
        from unittest import mock
        files = len(Attachment._meta.get_field("file").storage.listdir("attachments")[1])
        with mock.patch.object(archives, "_reset_numbering", side_effect=RuntimeError), \
                self.assertRaisesMessage(ValidationError, "nothing was changed"):
            archives.restore_inventory(CLI, self.path)
        self.assertEqual(everything(), self.before)
        self.assertEqual(len(Attachment._meta.get_field("file").storage.listdir("attachments")[1]), files)

    def test_permissions(self):
        for user in (self.viewer, self.standard, self.manager):
            with self.assertRaises(PermissionDenied):
                archives.export_inventory(Actor.web(user))
            with self.assertRaises(PermissionDenied):
                archives.restore_inventory(Actor.web(user), self.path)


class ConfigArchive(AppTestCase):
    def setUp(self):
        SiteSettings.load()
        SiteSettings.objects.update(site_name="Example Branch", default_theme="plum", remember_days=12)
        accounts.save_role(CLI, name="Auditor", capabilities=["audit.view"])
        accounts.update_user(CLI, self.standard, extra=["audit.view"], email="s@example.com", full_name="Sami")
        accounts.set_active(CLI, self.viewer, False)
        self.secret = pyotp.random_base32()
        self.codes = twofactor.enable(CLI, self.manager, self.secret, pyotp.TOTP(self.secret).now())
        self.data = archives.export_config(CLI, PASSPHRASE)

    def restore(self, actor=CLI, passphrase=PASSPHRASE):
        archives.restore_config(actor, archives.read_config(self.data, passphrase))

    def mess_up(self):
        SiteSettings.objects.update(site_name="Broken", default_theme="racking", remember_days=0)
        accounts.save_role(CLI, role=self.standard.role, name="Standard User", capabilities=[])
        accounts.update_user(CLI, self.standard, extra=[], email="", full_name="Nobody")
        accounts.reset_password(CLI, self.standard, "velvet-harbour-kettle-3")
        accounts.set_active(CLI, self.viewer, True)
        twofactor.disable(CLI, self.manager)
        self.make_user("intruder", "administrator")

    def test_nothing_readable_in_the_file(self):
        for word in (b"Example Branch", b"manager", b"argon", b"md5$", self.secret.encode(), b"username"):
            self.assertNotIn(word, self.data)

    def test_everything_comes_back(self):
        item = self.make_item()
        log = AuditEvent.objects.count()
        self.mess_up()
        self.restore()
        site = SiteSettings.load()
        self.assertEqual((site.site_name, site.default_theme, site.remember_days), ("Example Branch", "plum", 12))
        standard = User.objects.get(username="standard")
        self.assertEqual((standard.full_name, standard.email), ("Sami", "s@example.com"))
        self.assertTrue(standard.can("audit.view") and standard.can("items.add"))
        self.assertFalse(User.objects.get(username="viewer").is_active)
        self.assertFalse(User.objects.get(username="intruder").is_active)
        self.assertEqual(Role.objects.get(slug="auditor").codes, {"audit.view"})
        self.assertTrue(Item.objects.filter(pk=item.pk).exists())
        self.assertGreater(AuditEvent.objects.count(), log)

    def test_people_sign_in_with_the_old_password_and_codes(self):
        self.mess_up()
        self.restore()
        self.sign_in(self.standard)
        self.assertEqual(self.client.get("/items/new/").status_code, 200)
        client = self.client_class()
        self.assertRedirects(client.post("/login/", {"username": "manager", "password": PASSWORD}), "/login/code/")
        code = pyotp.TOTP(self.secret).now()
        self.assertEqual(client.post("/login/code/", {"code": code}).status_code, 302)

    @override_settings(FIELD_ENCRYPTION_KEY="a-completely-different-server")
    def test_two_step_sign_in_survives_a_move_to_another_server(self):
        self.restore()
        manager = User.objects.get(username="manager")
        self.assertEqual(twofactor.decrypt(manager.totp_secret), self.secret)
        self.assertTrue(twofactor.verify(CLI, manager, pyotp.TOTP(self.secret).now()))

    def test_onto_a_fresh_server(self):
        """The new server has one administrator with another name, who does the restore."""
        fresh = self.make_user("newadmin", "administrator")
        self.restore(Actor.web(fresh))
        fresh = User.objects.get(pk=fresh.pk)
        self.assertTrue(fresh.is_active and fresh.is_administrator and fresh.check_password(PASSWORD))
        self.assertTrue(User.objects.get(username="boss").is_active)

    def test_whoever_restores_is_not_locked_out(self):
        accounts.reset_password(CLI, self.admin, "velvet-harbour-kettle-3", must_change=False)
        client = self.client_class()
        client.post("/login/", {"username": "boss", "password": "velvet-harbour-kettle-3"})
        other = self.sign_in(self.standard, self.client_class(), remember="on")
        self.restore(Actor.web(User.objects.get(pk=self.admin.pk)))
        self.assertEqual(client.get("/manage/users/").status_code, 200)
        self.assertTrue(User.objects.get(pk=self.admin.pk).check_password("velvet-harbour-kettle-3"))
        self.assertEqual(other.get("/items/").status_code, 302, "everyone else signs in again")
        self.assertFalse(Device.objects.exists())

    def test_wrong_passphrase_and_damage(self):
        self.mess_up()
        for data, passphrase in ((self.data, "wrong passphrase here"), (self.data[:-5], PASSPHRASE),
                                 (self.data.replace(archives.MAGIC, b"SOMETHING-ELSE"), PASSPHRASE), (b"", PASSPHRASE)):
            with self.assertRaises(ValidationError):
                archives.read_config(data, passphrase)
        self.assertEqual(SiteSettings.load().site_name, "Broken")
        with self.assertRaises(ValidationError):
            archives.export_config(CLI, "short")

    def test_a_backup_without_an_active_administrator_is_refused(self):
        content = archives.read_config(self.data, PASSPHRASE)
        for user in content["users"]:
            user["is_active"] = False
        names = set(User.objects.filter(is_active=True).values_list("username", flat=True))
        with self.assertRaisesMessage(ValidationError, "lock everyone out"):
            archives.restore_config(CLI, content)
        self.assertEqual(set(User.objects.filter(is_active=True).values_list("username", flat=True)), names)

    def test_swapped_names_and_addresses(self):
        User.objects.filter(pk=self.standard.pk).update(email="")
        User.objects.filter(pk=self.manager.pk).update(email="s@example.com")
        self.restore()
        self.assertEqual(User.objects.get(username="standard").email, "s@example.com")

    def test_only_full_administrators(self):
        helper = self.make_user("helper", "view-only", extra=["backups.manage", "settings.manage", "users.manage"])
        for user in (self.standard, self.manager, helper):
            with self.assertRaises(PermissionDenied):
                archives.export_config(Actor.web(user), PASSPHRASE)
            with self.assertRaises(PermissionDenied):
                self.restore(Actor.web(user))


class RestoreInTheBrowser(AppTestCase):
    def setUp(self):
        self.item = self.make_item("Precious")
        self.sign_in(self.admin)

    def download(self, path, **data):
        response = self.client.post(path, data)
        self.assertIn("attachment", response["Content-Disposition"])
        return b"".join(response.streaming_content) if response.streaming else response.content

    def upload(self, content, **data):
        return self.client.post("/manage/backups/restore/", {"file": SimpleUploadedFile("b", content), **data})

    def test_inventory_needs_check_password_and_confirmation(self):
        content = self.download("/manage/backups/inventory/")
        self.assertEqual(list(archives.incoming().glob("*.zip")), [])
        services.delete_item(CLI, self.item)
        response = self.upload(content)
        self.assertRegex(response.url, r"/manage/backups/restore/\d+/")
        self.assertContains(self.client.get(response.url), "1 item in")
        self.assertEqual(RestoreJob.objects.get().status, "checked")
        self.assertContains(self.client.post(response.url, {"password": "wrong"}), "isn&#x27;t your password")
        self.assertEqual(RestoreJob.objects.get().status, "checked")
        self.assertRedirects(self.client.post(response.url, {"password": PASSWORD}), "/manage/backups/")
        self.assertEqual(RestoreJob.objects.get().status, "requested")
        self.assertFalse(Item.objects.exists(), "only the scheduler does the work")
        self.assertEqual(self.client.get(response.url).status_code, 404, "it can't be confirmed twice")
        for path in archives.incoming().glob("*.zip"):
            path.unlink()

    def test_configuration_is_parked_encrypted(self):
        content = self.download("/manage/backups/configuration/", passphrase=PASSPHRASE, repeat=PASSPHRASE)
        self.assertRedirects(self.upload(content, passphrase="not the right one"), "/manage/backups/")
        self.assertFalse(RestoreJob.objects.exists())
        self.assertEqual(self.upload(content, passphrase=PASSPHRASE).status_code, 302)
        self.assertNotIn("boss", RestoreJob.objects.get().payload)

    def test_bad_passphrases_and_files(self):
        for first, second in (("short", "short"), (PASSPHRASE, "different passphrase")):
            self.assertRedirects(self.client.post("/manage/backups/configuration/", {"passphrase": first, "repeat": second}),
                                 "/manage/backups/")
        for content in (b"rubbish", b"PK\x03\x04rubbish"):
            self.assertContains(self.client.post("/manage/backups/restore/", {
                "file": SimpleUploadedFile("b.zip", content)}, follow=True), "not an inventory backup")
        self.assertEqual(list(archives.incoming().glob("*.zip")), [])

    def test_another_persons_restore_cannot_be_confirmed(self):
        self.upload(self.download("/manage/backups/inventory/"))
        job = RestoreJob.objects.get()
        second = self.make_user("second", "administrator")
        client = self.sign_in(second, self.client_class())
        self.assertEqual(client.get(f"/manage/backups/restore/{job.pk}/").status_code, 404)
        (archives.incoming() / job.upload).unlink()


class NameAndLogo(AppTestCase):
    def settings_data(self):
        page = self.client.get("/manage/settings/")
        return {k: v for k, v in page.context["form"].initial.items() if v not in (None, False)}

    def test_change_name_and_logo(self):
        self.sign_in(self.admin)
        self.assertContains(self.client.get("/"), "What&#x27;s in the Box")
        self.client.post("/manage/settings/", {**self.settings_data(), "site_name": "Jeddah HQ", "logo": picture()})
        page = self.client_class().get("/login/")
        self.assertContains(page, "Jeddah HQ")
        address = re.search(r'src="(/logo/[^"]+)"', page.content.decode())[1]
        self.assertTrue(self.client_class().get(address).getvalue().startswith(b"\x89PNG"))
        data = archives.read_config(archives.export_config(CLI, PASSPHRASE), PASSPHRASE)
        self.client.post("/manage/settings/", {**self.settings_data(), "remove_logo": "on"})
        self.assertEqual(self.client_class().get("/logo/").status_code, 404)
        archives.restore_config(CLI, data)
        self.assertEqual(self.client_class().get("/logo/").status_code, 200)

    def test_logo_must_be_a_picture(self):
        self.sign_in(self.admin)
        page = self.client.post("/manage/settings/", {
            **self.settings_data(), "site_name": "Changed", "logo": SimpleUploadedFile("l.svg", b"<svg onload=x>")})
        self.assertContains(page, "Use a JPEG, PNG or WebP")
        self.assertEqual(SiteSettings.load().site_name, "What's in the Box")

    def test_standard_logo_files(self):
        folder = Path(__file__).resolve().parent.parent / "static"
        for name in ("logo.svg", "logo-wordmark.svg", "logo-wordmark-light.svg", "favicon.svg"):
            text = (folder / name).read_text()
            self.assertTrue(text.startswith("<svg") and "<script" not in text and "<text" not in text, name)

