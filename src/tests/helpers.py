import tempfile
from pathlib import Path

from django.db import connection
from django.test import TestCase, override_settings

from accounts.models import Role
from accounts.services import create_user
from core.actor import Actor
from inventory import services
from inventory.models import Category, Group, Location

PASSWORD = "copper-ladder-moon-9"
CLI = Actor.cli()


# Tests speak plain HTTP to the test client; transport settings have their own tests.
@override_settings(SECURE_SSL_REDIRECT=False, EXTRA_HOSTS=["testserver"],
                   PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"],
                   STORAGES={"default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
                             "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}})
class AppTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # A folder for uploads of its own, because tests that run side by side look at what is left in it.
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        (Path(folder.name) / "incoming").mkdir()
        cls.enterClassContext(override_settings(MEDIA_ROOT=folder.name, FILE_UPLOAD_TEMP_DIR=f"{folder.name}/incoming"))

    @classmethod
    def setUpTestData(cls):
        cls.admin = cls.make_user("boss", "administrator")
        cls.manager = cls.make_user("manager", "inventory-manager")
        cls.standard = cls.make_user("standard", "standard-user")
        cls.viewer = cls.make_user("viewer", "view-only")
        cls.category = Category.objects.get(name="Switches")
        cls.group = services.save_entry(CLI, Group, name="Spares")
        cls.shelf = services.save_entry(CLI, Location, room="Store", spot="Shelf A2")
        cls.box = services.save_entry(CLI, Location, kind="box", room="Store", spot="")

    @staticmethod
    def make_user(name, role, **kwargs):
        kwargs.setdefault("must_change_password", False)
        return create_user(CLI, username=name, role=Role.objects.get(slug=role), password=PASSWORD, **kwargs)

    def sign_in(self, user, client=None, **extra):
        client = client or self.client
        response = client.post("/login/", {"username": user.username, "password": PASSWORD, **extra})
        self.assertEqual(response.status_code, 302, "sign-in failed")
        return client

    @staticmethod
    def counted():
        """A category of things that are used up."""
        return services.save_entry(CLI, Category, name="Cable ties", tracking=Category.Tracking.COUNTED)

    def make_item(self, name="Catalyst 9200", quantity=5, location=None, **values):
        """One counted amount, unless `piece` or a required serial number says otherwise."""
        values = {"category": self.category, "piece": None if values.get("serial_number") else False, **values}
        return services.create_item(CLI, name=name, stock=[(location or self.shelf, quantity)], **values)

    def make_pieces(self, quantity=5, product=None, location=None, **values):
        """Pieces #1, #2 and so on of one model."""
        product = product or services.create_product(CLI, name="FortiGate 40F", category=self.category)
        return services.add_items(CLI, product, stock=[(location or self.shelf, quantity)], **values)


class KeepsAuditTrigger:
    """For TransactionTestCase, which empties tables with TRUNCATE; the audit log refuses that."""

    def _fixture_teardown(self):
        with connection.cursor() as cursor:
            cursor.execute("ALTER TABLE audit_auditevent DISABLE TRIGGER USER")
        super()._fixture_teardown()
        with connection.cursor() as cursor:
            cursor.execute("ALTER TABLE audit_auditevent ENABLE TRIGGER USER")
