"""Appearance, headers, command line, scheduler, backup and restore."""
import io
import json
import os
import re
import tarfile
import tempfile
from datetime import timedelta
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import CommandError, call_command
from django.db import connection
from django.test import Client, SimpleTestCase, TransactionTestCase, override_settings
from django.utils import timezone

from accounts import twofactor
from accounts.models import Role, User
from accounts.services import create_user, update_user
from audit.models import AuditEvent
from core import archives, backups
from core.appearance import FONTS, THEMES
from core.management.commands.build_assets import fonts_css, themes_css
from core.management.commands.run_scheduler import backup_due, tick
from core.models import BackupJob, RestoreJob, SiteSettings
from documents.models import OutgoingEmail
from inventory import services
from inventory.icons import CATEGORY_ICONS, UI_ICONS
from inventory.models import Attachment, Category, Item, Location

from .helpers import CLI, PASSWORD, AppTestCase, KeepsAuditTrigger

STATIC = Path(settings.BASE_DIR) / "static"


def contrast(first, second):
    def luminance(colour):
        channels = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    light, dark = sorted((luminance(first), luminance(second)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


class Themes(SimpleTestCase):
    def test_every_palette_is_readable(self):
        text_pairs = [("ink", "bg"), ("ink", "surface"), ("ink", "sunken"), ("muted", "bg"), ("muted", "surface"),
                      ("muted", "sunken"), ("accent", "bg"), ("accent", "surface"), ("accent", "sunken"),
                      ("accent_ink", "accent"), ("bar_ink", "bar"), ("label_ink", "label")]
        for theme in THEMES:
            for mode in ("light", "dark"):
                colours = getattr(theme, mode)
                for front, back in text_pairs:
                    self.assertGreaterEqual(contrast(colours[front], colours[back]), 4.5,
                                            f"{theme.key} {mode}: {front} on {back}")
                danger, tint = ("#b3261e", "#fbe9e7") if mode == "light" else ("#ff9d94", "#43201d")
                for back in (colours["surface"], colours["bg"], tint):
                    self.assertGreaterEqual(contrast(danger, back), 4.5, f"{theme.key} {mode}: danger")

    def test_white_icons_on_category_colours(self):
        css = (STATIC / "css/app.css").read_text()
        colours = re.findall(r"--cat: (#\w{6})", css)
        self.assertEqual(len(colours), 12)
        for colour in colours:
            self.assertGreaterEqual(contrast(colour, "#ffffff"), 4.5, colour)

    def test_generated_files_are_current(self):
        self.assertEqual((STATIC / "css/themes.css").read_text(), themes_css())
        self.assertEqual((STATIC / "css/fonts.css").read_text(), fonts_css(STATIC / "fonts"))
        sprite = (STATIC / "icons.svg").read_text()
        for name in CATEGORY_ICONS + UI_ICONS:
            self.assertIn(f'id="{name}"', sprite)

    def test_nothing_loads_from_the_internet(self):
        files = [*STATIC.rglob("*.css"), *STATIC.rglob("*.js"), *(Path(settings.BASE_DIR) / "templates").rglob("*.html")]
        for path in files:
            found = re.findall(r"""(?:src|href)=["']https?:|url\(["']?https?:|@import""", path.read_text())
            self.assertEqual(found, [], path)


class Appearance(AppTestCase):
    def test_choices_are_saved_per_person(self):
        self.sign_in(self.viewer)
        self.client.post("/appearance/", {"theme": "plum", "mode": "dark", "font": "atkinson", "text_size": "large",
                                          "density": "compact"})
        self.assertContains(self.client.get("/"), 'data-theme="plum" data-mode="dark" data-font="atkinson"')
        self.client.post("/appearance/", {"reset": "1"})
        self.assertContains(self.client.get("/"), 'data-theme="racking" data-mode="auto" data-font="barlow"')

    def test_every_theme_and_font_renders(self):
        self.sign_in(self.viewer)
        for theme in THEMES:
            self.client.post("/appearance/", {"theme": theme.key, "font": FONTS[0][0]})
            self.assertContains(self.client.get("/"), f'data-theme="{theme.key}"')

    def test_layout_switches_earlier_for_larger_text(self):
        self.sign_in(self.viewer)
        self.assertContains(self.client.get("/"), 'phone.css" media="(max-width: 704px)"')
        self.client.post("/appearance/", {"text_size": "larger"})
        self.assertContains(self.client.get("/"), 'phone.css" media="(max-width: 880px)"')

    def test_invalid_choice_is_ignored(self):
        self.sign_in(self.viewer)
        self.client.post("/appearance/", {"theme": '"><script>'})
        self.viewer.refresh_from_db()
        self.assertEqual(self.viewer.theme, "")

    def test_administrators_can_fix_one_look(self):
        SiteSettings.load()
        SiteSettings.objects.update(allow_personal_appearance=False, default_theme="toner")
        User.objects.filter(pk=self.viewer.pk).update(theme="plum")
        self.sign_in(self.viewer)
        self.assertContains(self.client.get("/"), 'data-theme="toner"')
        self.assertEqual(self.client.get("/appearance/").status_code, 404)


class Headers(AppTestCase):
    def test_security_headers(self):
        self.sign_in(self.viewer)
        response = self.client.get("/")
        policy = response["Content-Security-Policy"]
        self.assertIn("default-src 'none'", policy)
        self.assertNotIn("unsafe", policy)
        self.assertEqual(response["X-Frame-Options"], "DENY")
        self.assertEqual(response["X-Content-Type-Options"], "nosniff")
        self.assertEqual(response["Cache-Control"], "no-store")

    def test_pages_have_nothing_inline(self):
        item = self.make_item()
        self.sign_in(self.admin)
        for path in ("/", "/items/", f"/items/{item.pk}/", "/items/new/", "/appearance/", f"/manage/users/{self.viewer.pk}/",
                     
                     "/manage/categories/new/", "/labels/?all=1", "/manage/groups/new/", "/items/new/", "/loans/",
                     "/account/two-step/", f"/b/{self.box.pk}/put"):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)
            page = response.content.decode()
            self.assertNotRegex(page, r"<script(?![^>]*\ssrc=)|\sstyle=|\son\w+=|<style", path)

    def test_error_pages(self):
        self.sign_in(self.viewer)
        self.assertContains(self.client.get("/items/999999/"), "may have been deleted", status_code=404)


class CommandLine(AppTestCase):
    def ctl(self, *args, stdin=None):
        out = io.StringIO()
        with mock.patch("sys.stdin", io.StringIO(stdin or "")):
            call_command("ctl", *args, stdout=out)
        return out.getvalue()

    def test_users(self):
        self.ctl("create-admin", "root2", "--password-stdin", stdin=f"{PASSWORD}\n")
        self.ctl("user", "create", "ali", "--role", "inventory-manager", "--password-stdin", stdin=f"{PASSWORD}\n")
        self.assertTrue(User.objects.get(username="ali").must_change_password)
        self.ctl("user", "edit", "ali", "--name", "Ali H", "--email", "ali@example.test", "--rename", "ali.h")
        self.ctl("user", "set-role", "ali.h", "standard-user")
        self.ctl("user", "grant", "ali.h", "items.add")
        user = User.objects.get(username="ali.h")
        self.assertEqual((user.full_name, user.role.slug, user.can("items.add")), ("Ali H", "standard-user", True))
        self.ctl("user", "deactivate", "ali.h")
        self.assertIn("no", self.ctl("user", "list").split("ali.h")[1].splitlines()[0])
        self.assertEqual(AuditEvent.objects.first().source, "cli")

    def test_same_rules_as_the_browser(self):
        for args, stdin in ((("create-admin", "weak", "--password-stdin"), "short\n"),
                            (("create-admin", "boss", "--password-stdin"), f"{PASSWORD}\n"),
                            (("create-admin", "nopass"), None),
                            (("user", "deactivate", "boss"), None),
                            (("item", "add", "--name", "x", "--category", "Switches", "--room", "Store", "--spot",
                              "Shelf A2"), None)):
            with self.assertRaises(CommandError):
                self.ctl(*args, stdin=stdin)

    def test_items(self):
        self.ctl("item", "add", "--name", "Drill", "--category", "miscellaneous", "--room", "Store", "--spot", "shelf a2",
                 "--quantity", "3", "--part-number", "D-1")
        item = Item.objects.get()
        self.ctl("item", "edit", str(item.pk), "--manufacturer", "Bosch")
        self.assertIn("now 1", self.ctl("item", "stock", str(item.pk), "--change", "-2"))
        self.assertIn("Bosch", self.ctl("item", "show", str(item.pk)))
        self.assertIn("Drill", self.ctl("item", "list", "bosch"))
        self.assertIn("Drill", self.ctl("export-csv"))
        self.ctl("item", "delete", str(item.pk), "--yes")
        self.assertFalse(Item.objects.exists())

    def test_no_password_argument_exists(self):
        source = (Path(settings.BASE_DIR) / "core/management/commands/ctl.py").read_text()
        self.assertEqual(re.findall(r'"--password(?!-stdin)[\w-]*"', source), [])


class Schedule(AppTestCase):
    def at(self, hour, day=10):
        return timezone.localtime().replace(year=2030, month=1, day=day, hour=hour, minute=5)

    def job(self, when, status):
        job = BackupJob.objects.create(trigger="schedule", status=status)
        BackupJob.objects.filter(pk=job.pk).update(requested_at=when)

    def test_once_a_day_with_retry(self):
        site = SiteSettings.load()
        self.assertTrue(backup_due(site, self.at(3)))
        self.job(self.at(3), "failed")
        self.assertFalse(backup_due(site, self.at(3) + timedelta(minutes=10)))
        self.assertTrue(backup_due(site, self.at(4)))
        self.job(self.at(4), "done")
        self.assertFalse(backup_due(site, self.at(23)))
        self.assertFalse(backup_due(site, self.at(1, day=11)))
        self.assertTrue(backup_due(site, self.at(2, day=11)))
        site.backup_enabled = False
        self.assertFalse(backup_due(site, self.at(2, day=11)))

    def test_retention_keeps_the_minimum(self):
        with tempfile.TemporaryDirectory() as folder, override_settings(BACKUP_ROOT=folder):
            for day in range(1, 11):
                Path(folder, f"inventory-202001{day:02}-020000.tar").touch()
            Path(folder, "keep-me.txt").touch()
            SiteSettings.load()
            SiteSettings.objects.update(backup_keep_minimum=4)
            self.assertEqual(len(backups.apply_retention()), 6)
            self.assertEqual(backups.list_backups()[0]["name"], "inventory-20200110-020000.tar")
            self.assertTrue(Path(folder, "keep-me.txt").exists())

    def test_download_names_cannot_escape_the_folder(self):
        for name in ("../../etc/passwd", "inventory-20200101-000000.tar/../x", "", "inventory-20200101-000000.tar\n"):
            self.assertIsNone(backups.find_backup(name))


class BackupAndRestore(KeepsAuditTrigger, TransactionTestCase):
    """The real tools against the real test database."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        media, saved = Path(folder.name, "media"), Path(folder.name, "backups")
        changes = override_settings(MEDIA_ROOT=str(media), BACKUP_ROOT=str(saved), EXTRA_HOSTS=["testserver"],
                                    SECURE_SSL_REDIRECT=False, STORAGES={
            **settings.STORAGES, "default": {"BACKEND": "django.core.files.storage.FileSystemStorage",
                                             "OPTIONS": {"location": str(media)}}})
        changes.enable()
        self.addCleanup(changes.disable)
        call_command("migrate", verbosity=0)
        self.category = services.save_entry(CLI, Category, name="Restorable")
        shelf = services.save_entry(CLI, Location, room="Room")
        self.item = services.create_item(CLI, name="Original", category=self.category, stock=[(shelf, 5)])
        self.file = services.add_attachment(CLI, self.item, SimpleUploadedFile("a.pdf", b"%PDF-1.7 hello"))

    def test_full_cycle(self):
        path = backups.create_backup(CLI, "cli")
        self.assertEqual(oct(path.stat().st_mode)[-3:], "640")
        self.assertEqual(len(backups.verify(path)["files"]), 2)

        services.update_item(CLI, self.item, name="Changed")
        services.delete_attachment(CLI, self.file)
        extra = services.add_attachment(CLI, self.item, SimpleUploadedFile("b.pdf", b"%PDF-1.7 later"))
        safety = backups.restore(CLI, path)

        self.assertEqual(Item.objects.get(pk=self.item.pk).name, "Original")
        self.assertEqual(Attachment.objects.get().file.read(), b"%PDF-1.7 hello")
        self.assertFalse(Path(extra.file.path).exists())
        self.assertEqual(AuditEvent.objects.first().action, "backup.restored")
        with connection.cursor() as cursor:
            cursor.execute("SELECT count(*) FROM pg_trigger WHERE tgname LIKE 'audit_no_%%'", [])
            self.assertEqual(cursor.fetchone()[0], 2)

        backups.restore(CLI, safety)  # and back again
        self.assertEqual(Item.objects.get(pk=self.item.pk).name, "Changed")

    def test_damaged_backup_changes_nothing(self):
        path = backups.create_backup(CLI, "cli")
        data = bytearray(path.read_bytes())
        at = data.index(b"%PDF-1.7 hello")
        data[at + 10] ^= 1
        path.write_bytes(data)
        with self.assertRaisesMessage(backups.BackupError, "damaged"):
            backups.restore(CLI, path)
        self.assertEqual(Item.objects.get().name, "Original")

    def test_failure_inside_the_database_rolls_back(self):
        path = backups.create_backup(CLI, "cli")
        services.update_item(CLI, self.item, name="Current")
        real = backups._run

        def broken(command, **kwargs):
            result = real(command, **kwargs)
            if command[0] == "pg_restore" and any("--file=" in part for part in command):
                script = Path(next(p for p in command if p.startswith("--file="))[7:])
                script.write_text(script.read_text() + "\nSELECT no_such_function();\n")
            return result

        with mock.patch.object(backups, "_run", broken), self.assertRaises(backups.BackupError):
            backups.restore(CLI, path)
        self.assertEqual(Item.objects.get().name, "Current")

    def test_unsafe_archive_is_refused(self):
        path = backups.root() / "inventory-20200101-000000.tar"
        with tarfile.open(path, "w") as tar:
            tar.addfile(tarfile.TarInfo("../../escape"), io.BytesIO())
        with self.assertRaises(backups.BackupError):
            backups.restore(CLI, path)

    def test_partial_restores_by_the_scheduler(self):
        SiteSettings.load()
        SiteSettings.objects.update(backup_enabled=False, site_name="Before")
        role = Role.objects.get(slug="administrator")
        admin = create_user(CLI, username="chief", role=role, password=PASSWORD, must_change_password=False)
        inventory = archives.export_inventory(CLI)
        config = archives.read_config(archives.export_config(CLI, "a long passphrase"), "a long passphrase")
        services.update_item(CLI, self.item, name="Changed")
        SiteSettings.objects.update(site_name="After")
        now = timezone.now()
        jobs = [
            RestoreJob.objects.create(kind="inventory", upload=inventory.name, requested_by=admin, made_at=now,
                                      status="requested"),
            RestoreJob.objects.create(kind="config", payload=twofactor.encrypt(json.dumps(config)), requested_by=admin,
                                      made_at=now, status="requested"),
            RestoreJob.objects.create(kind="inventory", upload="missing.zip", requested_by=admin, made_at=now,
                                      status="requested")]
        tick()
        for job, status in zip(jobs, ("done", "done", "failed"), strict=True):
            job.refresh_from_db()
            self.assertEqual((job.status, job.payload, job.upload), (status, "", ""), job.error)
            self.assertIsNotNone(backups.find_backup(job.safety))
        self.assertEqual(Item.objects.get().name, "Original")
        self.assertEqual(Attachment.objects.get().file.read(), b"%PDF-1.7 hello")
        self.assertEqual(SiteSettings.load().site_name, "Before")
        self.assertFalse(inventory.exists())

    def test_partial_backups_on_the_command_line(self):
        def ctl(*args, stdin=""):
            out = io.StringIO()
            with mock.patch("sys.stdin", io.StringIO(stdin)):
                call_command("ctl", *args, stdout=out)
            return out.getvalue()

        ctl("create-admin", "chief", "--password-stdin", stdin=f"{PASSWORD}\n")
        ctl("site-name", "Jeddah")
        inventory = ctl("backup", "inventory").split()[-1]
        config = ctl("backup", "config", "--passphrase-stdin", stdin="a long passphrase\n").split()[-1]
        services.delete_item(CLI, self.item)
        ctl("site-name", "Changed")
        ctl("restore-inventory", inventory, "--yes")
        with self.assertRaises(CommandError):
            ctl("restore-config", config, "--yes", "--passphrase-stdin", stdin="wrong passphrase\n")
        ctl("restore-config", config, "--yes", "--passphrase-stdin", stdin="a long passphrase\n")
        self.assertEqual(Item.objects.get().name, "Original")
        self.assertEqual(ctl("site-name").strip(), "Jeddah")

    def test_browser_request_is_carried_out_by_the_scheduler(self):
        SiteSettings.load()
        SiteSettings.objects.update(backup_enabled=False)
        backups.request_backup(CLI)
        tick()
        self.assertEqual(BackupJob.objects.get().status, "done")
        self.assertEqual(len(backups.list_backups()), 1)

    # --- A full backup, uploaded in the browser ---

    def chief(self, name="chief", role="administrator"):
        user = create_user(CLI, username=name, role=Role.objects.get(slug=role), password=PASSWORD,
                           must_change_password=False)
        client = Client()
        client.post("/login/", {"username": name, "password": PASSWORD})
        return user, client

    def upload(self, client, path, name="inventory-20260101-020000.tar"):
        return client.post("/manage/backups/restore/", {"file": SimpleUploadedFile(name, path.read_bytes())}, follow=True)

    def quiet(self):
        """No daily backup, which would otherwise run in the same round."""
        SiteSettings.load()
        SiteSettings.objects.update(backup_enabled=False)

    def test_full_backup_through_the_browser(self):
        self.quiet()
        _, client = self.chief()
        path = backups.create_backup(CLI, "cli")
        services.update_item(CLI, self.item, name="Changed")
        self.chief("newcomer")

        page = self.upload(client, path)
        self.assertContains(page, "1 item, 1 user and 1 file, saved by version")
        self.assertContains(page, "Replace everything")
        self.assertNotContains(page, "active in this backup")
        address = page.request["PATH_INFO"]
        self.assertContains(client.post(address, {"password": "wrong"}), "your password")
        tick()
        self.assertEqual(Item.objects.get().name, "Changed")  # nothing happens before it is confirmed

        self.assertRedirects(client.post(address, {"password": PASSWORD}), "/manage/backups/")
        tick()
        self.assertEqual(Item.objects.get().name, "Original")
        self.assertEqual(Attachment.objects.get().file.read(), b"%PDF-1.7 hello")
        self.assertFalse(User.objects.filter(username="newcomer").exists())
        self.assertRedirects(client.get("/manage/backups/"), "/login/?next=/manage/backups/")
        event = AuditEvent.objects.first()
        self.assertEqual((event.action, event.actor.username), ("backup.restored", "chief"))
        self.assertIn("inventory-20260101-020000.tar", event.note)
        job = RestoreJob.objects.get()
        self.assertEqual((job.kind, job.status, job.payload, job.upload), ("full", "done", "", ""))
        self.assertIsNotNone(backups.find_backup(job.safety))
        self.assertEqual([p.name for p in archives.incoming().iterdir()], [])
        self.assertFalse(backups.is_closed())

        # The state before it can be uploaded too, and doesn't start its unfinished work again.
        client.post("/login/", {"username": "chief", "password": PASSWORD})
        page = self.upload(client, backups.find_backup(job.safety))
        client.post(page.request["PATH_INFO"], {"password": PASSWORD})
        tick()
        self.assertEqual(Item.objects.get().name, "Changed")
        self.assertEqual(set(RestoreJob.objects.values_list("status", flat=True)), {"done", "failed"})
        self.assertTrue(User.objects.filter(username="newcomer").exists())

    def test_somebody_who_is_not_in_the_backup_is_warned(self):
        self.quiet()
        self.chief()
        path = backups.create_backup(CLI, "cli")
        _, client = self.chief("newcomer")
        page = self.upload(client, path)
        self.assertContains(page, "active in this backup")
        client.post(page.request["PATH_INFO"], {"password": PASSWORD})
        tick()
        event = AuditEvent.objects.first()
        self.assertEqual((event.action, event.actor, event.actor_name), ("backup.restored", None, "newcomer"))
        self.assertFalse(RestoreJob.objects.exists())

    def test_bad_uploads_change_nothing(self):
        self.quiet()
        _, client = self.chief()
        path = backups.create_backup(CLI, "cli")
        original = path.read_bytes()

        def with_manifest(**changes):
            with tempfile.TemporaryDirectory() as folder:
                with tarfile.open(path) as tar:
                    tar.extractall(folder, filter="data")
                manifest = Path(folder, "manifest.json")
                manifest.write_text(json.dumps({**json.loads(manifest.read_text()), **changes}))
                out = Path(folder, "out.tar")
                with tarfile.open(out, "w") as tar:
                    for name in ("database.dump", "attachments", "manifest.json"):
                        tar.add(Path(folder, name), name)
                return out.read_bytes()

        for content, message in [
                (original[:len(original) // 2], "not a valid backup"),
                (original.replace(b"%PDF-1.7 hello", b"%PDF-1.7 hellO"), "damaged"),
                (with_manifest(migrations=["core.9999_future"]), "newer version"),
                (with_manifest(created="yesterday"), "not a valid backup"),
                (with_manifest(created=5), "not a valid backup"),
                (with_manifest(files=[]), "incomplete"),
                (with_manifest(files=5), "not a valid backup")]:
            with self.subTest(message):
                path.write_bytes(content)
                self.assertContains(self.upload(client, path), message)
        self.assertFalse(RestoreJob.objects.exists())
        self.assertEqual([p.name for p in archives.incoming().iterdir()], [])

    def test_only_administrators_restore_a_full_backup(self):
        path = backups.create_backup(CLI, "cli")
        user, client = self.chief("helper", "view-only")
        update_user(CLI, user, extra=["backups.manage"])
        self.assertContains(self.upload(client, path), "Only an administrator can restore a full backup.")
        self.assertFalse(RestoreJob.objects.exists())

    def test_a_backup_that_cannot_be_brought_up_to_date_is_undone(self):
        path = backups.create_backup(CLI, "cli")
        services.update_item(CLI, self.item, name="Current")
        extra = services.add_attachment(CLI, self.item, SimpleUploadedFile("b.pdf", b"%PDF-1.7 later"))
        user, _ = self.chief()
        parked = archives.incoming() / "x.tar"
        parked.write_bytes(path.read_bytes())
        self.quiet()
        job = RestoreJob.objects.create(kind="full", upload="x.tar", payload='{"name": "x.tar"}', requested_by=user,
                                        made_at=timezone.now(), status="requested")
        with mock.patch.object(backups, "call_command", side_effect=ValueError):
            tick()
        job.refresh_from_db()
        self.assertEqual(job.status, "failed")
        self.assertIn("put back", job.error)
        self.assertEqual(Item.objects.get().name, "Current")
        self.assertEqual(Path(extra.file.path).read_bytes(), b"%PDF-1.7 later")
        self.assertEqual(AuditEvent.objects.first().action, "backup.restore_failed")
        self.assertFalse(parked.exists())

    def test_an_uploaded_backup_cannot_start_programs(self):
        """Text inside a dump could hold commands for psql, such as one that starts a shell."""
        trace = Path(settings.MEDIA_ROOT) / "trace"
        room = "x" * 200
        with connection.cursor() as cursor:
            cursor.execute(f"COMMENT ON TABLE core_backupjob IS '{room}'")
        path = backups.create_backup(CLI, "cli")
        with tempfile.TemporaryDirectory() as folder:
            with tarfile.open(path) as tar:
                tar.extractall(folder, filter="data")
            dump, manifest = Path(folder, "database.dump"), Path(folder, "manifest.json")
            evil = f"';\n\\! touch {trace}\n--".encode()
            self.assertIn(room.encode(), dump.read_bytes())
            dump.write_bytes(dump.read_bytes().replace(room.encode(), evil.ljust(len(room), b"-")))
            content = json.loads(manifest.read_text())
            content["files"]["database.dump"] = backups._sha256(dump)
            manifest.write_text(json.dumps(content))
            with tarfile.open(path, "w") as tar:
                for name in ("database.dump", "attachments", "manifest.json"):
                    tar.add(Path(folder, name), name)
        services.update_item(CLI, self.item, name="Current")
        with self.assertRaisesMessage(backups.BackupError, "restricted"):
            backups.restore(CLI, path, uploaded_as="evil.tar")
        self.assertFalse(trace.exists())
        self.assertEqual(Item.objects.get().name, "Current")

    def test_closed_meanwhile(self):
        with backups.closed():
            response = Client().get("/login/")
            self.assertEqual(response.status_code, 503)
            self.assertContains(response, "being restored", status_code=503)
            self.assertEqual(Client().get("/healthz").status_code, 200)
        self.assertEqual(Client().get("/login/").status_code, 200)
        with self.assertRaises(ValueError), backups.closed():
            raise ValueError
        self.assertFalse(backups.is_closed())
        backups._notice().touch()  # left behind by a restart
        backups.reopen()
        self.assertFalse(backups.is_closed())
        backups._notice().touch()
        os.utime(backups._notice(), (0, 0))
        self.assertFalse(backups.is_closed())

    def test_old_emails_are_not_sent_again(self):
        user, _ = self.chief()
        OutgoingEmail.objects.create(requested_by=user, to=["a@example.com"], subject="Report", body="", filename="r.pdf",
                                     pdf=b"%PDF", next_try=timezone.now())
        backups.restore(CLI, backups.create_backup(CLI, "cli"))
        self.assertEqual(OutgoingEmail.objects.get().status, "failed")
