"""Inventories from version 1.2 and 1.3: the update itself, their backups and their spreadsheets.

The fixtures were made by those versions, with invented contents.
"""
import json
import zipfile
from collections import Counter
from pathlib import Path

from django.core.exceptions import ValidationError
from django.test import SimpleTestCase

from accounts.models import User
from audit.models import AuditEvent
from core import archives
from core.models import SiteSettings
from inventory import csv_io, services
from inventory.models import Attachment, Category, Group, Item, Loan, Location, Product, Stock
from inventory.upgrade_to_1_4 import is_old, upgrade

from .helpers import CLI, AppTestCase

FIXTURES = Path(__file__).parent / "fixtures"


def old_rows(version):
    with zipfile.ZipFile(FIXTURES / f"inventory-{version}.zip") as archive:
        return json.loads(archive.read("data.json"))


def table(rows, name):
    return {row["pk"]: row["fields"] for row in rows if row["model"] == f"inventory.{name}"}


class TheUpgrade(SimpleTestCase):
    """On plain rows. The migration and the restore of an old backup both use this."""

    def test_nothing_is_lost_or_added(self):
        for version in ("1.2", "1.3"):
            old = old_rows(version)
            new, _ = upgrade(old)
            self.assertTrue(is_old(old) and not is_old(new))
            for same in ("location", "stock", "attachment", "loan"):
                self.assertEqual(table(new, same), table(old, same), same)
            items, products = table(new, "item"), table(new, "product")
            self.assertEqual(items.keys(), table(old, "item").keys())
            for pk, before in table(old, "item").items():
                product = products[items[pk]["product"]]
                for name in ("name", "manufacturer", "model_number", "part_number", "unit"):
                    self.assertEqual(product[name].lower(), before[name].strip().lower())
                for name in ("serial_number", "notes", "created_at", "updated_at", "version", "is_archived"):
                    self.assertEqual(items[pk][name], before[name])
                self.assertIn(before["description"], (product["description"], items[pk]["description"]))
                self.assertEqual(sorted(items[pk]["extra"].values()), sorted((before.get("extra") or {}).values()))

    def test_running_it_twice_gives_the_same(self):
        self.assertEqual(upgrade(old_rows("1.3")), upgrade(old_rows("1.3")))

    def test_pieces_are_not_invented(self):
        held = Counter()
        new, _ = upgrade(old_rows("1.3"))
        for row in table(new, "stock").values():
            held[row["item"]] += row["quantity"]
        for pk, item in table(new, "item").items():
            self.assertFalse(item["number"] and held[pk] > 1)

    def test_numbers_are_unique_within_a_model(self):
        new, _ = upgrade(old_rows("1.3"))
        numbers = [(i["product"], i["number"]) for i in table(new, "item").values() if i["number"]]
        self.assertEqual(len(numbers), len(set(numbers)))
        for pk, product in table(new, "product").items():
            self.assertGreater(product["next_number"], max([n for p, n in numbers if p == pk], default=0))

    def test_groups_with_the_same_name_stay_apart(self):
        new, _ = upgrade(old_rows("1.3"))
        names = [g["name"].lower() for g in table(new, "group").values()]
        self.assertEqual(len(names), len(set(names)))
        self.assertIn("switches – spares", names)
        self.assertNotIn("general", names)


class OldBackups(AppTestCase):
    def test_restoring_them(self):
        for version in ("1.2", "1.3"):
            rows = old_rows(version)
            archives.restore_inventory(CLI, FIXTURES / f"inventory-{version}.zip")
            self.assertEqual(set(Item.objects.values_list("pk", flat=True)), set(table(rows, "item")))
            self.assertEqual(set(Location.objects.values_list("pk", flat=True)), set(table(rows, "location")))
            self.assertEqual(sum(Stock.objects.values_list("quantity", flat=True)),
                             sum(s["quantity"] for s in table(rows, "stock").values()))
            self.assertEqual((Loan.objects.count(), Attachment.objects.count()),
                             (len(table(rows, "loan")), len(table(rows, "attachment"))))
            self.assertEqual(SiteSettings.load().unsorted_group.name, "Unsorted")
            if version == "1.3":  # 1.2 had no codes yet, so those labels opened by number only
                self.assertEqual({pk: loc["code"] for pk, loc in table(rows, "location").items()},
                                 dict(Location.objects.values_list("pk", "code")))
            gates = Product.objects.get(name="FortiGate 40F")
            self.assertEqual(list(gates.items.order_by("number").values_list("number", flat=True)), [1, 2, 3, 4, 5])
            self.assertTrue(AuditEvent.objects.filter(action="upgrade.combined", object_id=gates.pk).exists())
            # Life goes on, with new numbers.
            made = services.add_items(CLI, gates, stock=[(Location.objects.active().first(), 1)])
            self.assertEqual(made[0].number, 6)
            self.assertGreater(made[0].pk, max(table(rows, "item")))
        self.sign_in(self.admin)
        for path in ("/", "/items/", "/manage/categories/", "/manage/groups/", f"/models/{gates.pk}/"):
            self.assertEqual(self.client.get(path).status_code, 200, path)

    def test_an_incomplete_one_changes_nothing(self):
        item = self.make_item()
        rows = [row for row in old_rows("1.3") if row["model"] != "inventory.group"]
        with self.assertRaisesMessage(ValidationError, "incomplete"):
            archives._upgrade(rows)
        self.assertEqual(Item.objects.get(), item)

    def test_who_did_it_is_kept_where_the_person_exists(self):
        sara = self.make_user("sara", "standard-user")
        archives.restore_inventory(CLI, FIXTURES / "inventory-1.3.zip")
        self.assertTrue(Item.objects.filter(created_by=sara).exists())
        self.assertFalse(User.objects.filter(username="guest").exists())


class OldSpreadsheets(AppTestCase):
    TEXT = (FIXTURES / "export-1.3.csv").read_text(encoding="utf-8-sig")

    def totals(self):
        return dict(sorted((p.name.lower() + p.unit, p.total) for p in Product.objects.with_totals()))

    def test_into_an_empty_inventory(self):
        result = csv_io.import_csv(CLI, self.TEXT, create_missing=True)
        self.assertEqual(result["rows"], result["created"] + result["updated"] + result["unchanged"])
        self.assertEqual(Product.objects.get(name__iexact="fortigate 40f").items.count(), 5)
        self.assertEqual(csv_io.import_csv(CLI, self.TEXT, create_missing=True)["created"], 0)

    def test_over_the_upgraded_inventory(self):
        """An export made before the update can be edited and imported after it."""
        archives.restore_inventory(CLI, FIXTURES / "inventory-1.3.zip")
        before, count = self.totals(), Item.objects.count()
        result = csv_io.import_csv(CLI, self.TEXT, create_missing=True)
        self.assertEqual(result["created"], 0)
        self.assertEqual((self.totals(), Item.objects.count()), (before, count))
        self.assertFalse(Group.objects.filter(name__iexact="general").exists())

    def test_general_means_no_group(self):
        csv_io.import_csv(CLI, "name,category,group,type,quantity,room,spot\n"
                               "Pen,Stationery,General,Consumable,5,Store,Shelf A2\n")
        self.assertEqual((Item.objects.get().groups.count(), Item.objects.with_totals().get().total), (0, 5))
        self.assertEqual(Category.objects.get(name="Stationery").tracking, "counted")
