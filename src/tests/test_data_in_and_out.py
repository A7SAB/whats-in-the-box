"""Everything that brings data in and out since models got versions, labels and templates: the update of an
existing inventory, its backups, packs and spreadsheets. The fixtures of 1.6 were made by 1.6.1, with invented contents."""
import copy
import hashlib
import io
import json
import tempfile
import zipfile
from datetime import timedelta
from importlib import import_module
from pathlib import Path
from unittest import mock

from django.apps import apps
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management import CommandError, call_command
from django.db import connection
from django.test import SimpleTestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from audit.models import AuditEvent
from core import archives
from core.actor import Actor
from inventory import csv_io, packs, services, setups
from inventory.alerts import find_alerts
from inventory.models import Attribute, Category, Item, Loan, Location, Product, SavedFilter, Stock, Template
from inventory.ready_templates import READY
from inventory.upgrade_to_1_7 import _setup, mend_filter, upgrade

from .helpers import CLI, AppTestCase
from .test_archives import everything
from .test_models_and_loans import picture
from .test_packs import pack_data

FIXTURES = Path(__file__).parent / "fixtures"
OLD = FIXTURES / "inventory-1.6.zip"
TEMPLATES = {"Cable 2 m (Acme)", "Cable 2 m (Bolt)", "cable 2 M (boxes)", "=Odd|name'", "Slide projector",
             "Ballpoint pen, black", "Plasters"}


def old_rows():
    with zipfile.ZipFile(OLD) as archive:
        return json.loads(archive.read("data.json"))


def table(rows, name):
    return {row["pk"]: row["fields"] for row in rows if row["model"] == f"inventory.{name}"}


# --- The update to 1.7 ------------------------------------------------------------

class TheUpgrade(SimpleTestCase):
    def test_what_has_or_had_a_record_stays_exactly_as_it_is(self):
        old, before = old_rows(), old_rows()
        new, notes, gone = upgrade(old)
        self.assertEqual(old, before)  # the rows that go in are left alone
        for name in ("category", "categoryfield", "group", "location", "item", "stock", "loan", "attachment"):
            self.assertEqual(table(new, name), table(old, name), name)
        kept = table(new, "product")
        self.assertEqual(kept, {pk: f for pk, f in table(old, "product").items() if pk in kept})
        self.assertEqual({p["name"] for p in kept.values()}, {
            "Notebook 14", "Archived tablet", "Paper A4", "Toner", "Own headphones", "Bicycle", "Once had one",
            "Ballpoint pen, blue"})
        self.assertEqual(len(gone) + len(kept), len(table(old, "product")))
        self.assertEqual(len(notes), len(gone))

    def test_the_others_become_templates_with_all_they_had(self):
        old = old_rows()
        new, notes, gone = upgrade(old)
        made = {t["name"]: t for t in table(new, "template").values()}
        self.assertEqual(set(made), TEMPLATES)
        cable = made["Cable 2 m (Acme)"]
        [before] = [p for p in table(old, "product").values() if p["part_number"] == "C-2"]
        self.assertEqual(cable["details"], {"name": "Cable 2 m", "manufacturer": "Acme", "part_number": "C-2", "unit": "pcs",
                                            "description": "Gray\n\nor black"})
        self.assertEqual((cable["setup"]["alert"]["at"], cable["image"], cable["created_by"], cable["created_at"]),
                         (0, before["image"], "omar", before["created_at"]))
        self.assertTrue(cable["image"])
        self.assertEqual({name for name, t in made.items() if t["is_archived"]}, {"Slide projector"})
        [note] = [n for n in notes if n[3] == "Cable 2 m (Acme)"]
        self.assertEqual((note[4]["usual location"], note[4]["warns at"], note[4]["brand"]),
                         ([None, "Store, Box 2"], [None, 0], [None, "Acme"]))

    def test_the_settings_are_complete(self):
        self.assertEqual(setups.clean_setup(_setup(3)), _setup(3))
        self.assertEqual(setups.clean_setup(_setup(2_000_000_000))["alert"]["at"], 1_000_000_000)

    def test_names_are_unique_in_a_category_and_fit(self):
        category = {"model": "inventory.category", "pk": 1, "fields": {"name": "A", "is_archived": False}}
        product = {**next(iter(table(old_rows(), "product").values())), "category": 1, "usual_location": None, "next_number": 1,
                   "image": "", "manufacturer": "", "model_number": "", "part_number": ""}
        long = "x" * 160
        rows = [category] + [{"model": "inventory.product", "pk": n, "fields": {**product, "name": name, "unit": unit, **more}}
                             for n, (name, unit, more) in enumerate([
                                 (long, "pcs", {}), (long.upper(), "boxes", {}), ("Tape", "pcs", {"manufacturer": "Acme"}),
                                 ("tape", "pcs", {"manufacturer": "ACME", "part_number": "7"}), ("Tape (7)", "pcs", {})], 1)]
        names = [t["name"] for t in table(upgrade(rows)[0], "template").values()]
        self.assertEqual(len({name.lower() for name in names}), 5)
        self.assertLessEqual(max(map(len, names)), 160)

    def test_a_saved_filter_looks_for_the_name_from_now_on(self):
        gone = {5: "Cable & plug"}
        self.assertEqual(mend_filter("category=2&model=5&sort=name", gone), "q=Cable+%26+plug&category=2&sort=name")
        self.assertEqual(mend_filter("q=red&model=5", gone), "q=red+Cable+%26+plug")
        for query in ("model=6", "q=model%3D5", "model=x", ""):
            self.assertEqual(mend_filter(query, gone), query)


class TheMigration(AppTestCase):
    """The step itself on a filled database. A real update from 1.6.1 was tried by hand as well."""

    def migrate(self):
        import_module("inventory.migrations.0018_empty_models_to_templates").turn(apps, connection.schema_editor())

    def test_only_empty_models_change(self):
        laptops = services.save_entry(CLI, Category, name="Laptops", tracking="pieces", serial_numbers="optional",
                                      details=[{"label": "Asset tag", "kind": "text", "required": True}])
        tag = laptops.fields.get().key
        lent, archived, personal, given = (services.add_items(CLI, services.create_product(
            CLI, name=name, category=laptops), stock=[(self.shelf, 1)], extra={tag: name}, **more)[0]
            for name, more in (("Lent", {}), ("Archived", {}), ("Personal", {"owner_name": "Noor"}), ("Given", {})))
        services.take(CLI, lent, self.shelf, 1, person="Noor", reason="Course")
        services.take(CLI, given, self.shelf, 1, person="Noor", reason="Gift", for_good=True)
        services.set_item_archived(CLI, archived, True)
        zero = self.make_item("Zero", 1, low_stock_at=2)
        services.adjust_stock(CLI, zero, self.shelf, -1)
        had = services.create_product(CLI, name="Had one", category=laptops)
        services.delete_item(CLI, services.add_items(CLI, had, stock=[(self.shelf, 1)], extra={tag: "1"})[0])
        never = services.create_product(Actor.web(self.manager), name="Never", category=laptops, low_stock_at=4,
                                        image=picture(), usual_location=self.box)
        services.save_filter(self.admin, "Mine", f"category={laptops.pk}&model={never.pk}")
        services.save_filter(self.admin, "Zero", f"model={zero.product_id}")
        before = everything()
        self.migrate()
        after = everything()
        for name in before.keys() - {"Product", "Template"}:
            self.assertEqual(after[name], before[name], name)
        self.assertEqual(after["Product"], [p for p in before["Product"] if p["id"] != never.pk])
        template = Template.objects.get(name="Never")
        self.assertEqual((template.category, template.details, template.setup, template.image.name, template.created_by,
                          template.created_at, template.updated_at),
                         (laptops, {"name": "Never", "unit": "pcs"}, _setup(4), never.image.name, self.manager,
                          never.created_at, never.updated_at))
        self.assertTrue(template.image.storage.exists(template.image.name))
        event = AuditEvent.objects.get(action="upgrade.template")
        self.assertEqual((event.actor_name, event.object_id, event.changes["usual location"], event.changes["warns at"]),
                         ("Upgrade to 1.7", template.pk, [None, str(self.box)], [None, 4]))
        self.assertIn(f"model {never.pk}", event.note)
        self.assertEqual(dict(SavedFilter.objects.values_list("name", "query")),
                         {"Mine": f"q=Never&category={laptops.pk}", "Zero": f"model={zero.product_id}"})
        self.assertEqual([alert.product for alert in find_alerts()], [zero.product])  # its number still works
        with self.assertRaisesMessage(ValidationError, "Asset tag is required"):  # and so do the details of the category
            services.add_items(CLI, lent.product, stock=[(self.shelf, 1)])
        # A template can be used at once, and new ones get new numbers.
        made = setups.create_product(CLI, template=template, category=laptops)
        self.assertEqual((made.name, made.low_stock_at, bool(made.image)), ("Never", 4, True))
        self.assertGreater(setups.save_template(CLI, name="Next").pk, template.pk)

    def test_running_it_again_changes_nothing(self):
        services.create_product(CLI, name="Never", category=self.category)
        self.migrate()
        before = everything()
        self.migrate()
        self.assertEqual(everything(), before)


# --- Backups of the inventory ---------------------------------------------------------

class Archives(AppTestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()  # tests that run at the same time look into the usual one
        self.addCleanup(folder.cleanup)
        change = override_settings(MEDIA_ROOT=folder.name)
        change.enable()
        self.addCleanup(change.disable)

    def restore(self, path=OLD):
        archives.restore_inventory(CLI, path)

    def test_one_of_1_6(self):
        services.save_filter(self.admin, "Cable", f"model={self.pk_of('C-2')}")
        self.restore()
        rows = old_rows()
        for model, names in ((Item, ("product", "number", "serial_number", "code", "notes", "extra", "is_archived", "version")),
                             (Stock, ("item", "location", "quantity")), (Location, ("room", "spot", "code")),
                             (Loan, ("item", "quantity", "person", "for_good", "note"))):
            self.assertEqual({pk: tuple(f[n] for n in names) for pk, f in table(rows, model._meta.model_name).items()},
                             {row[0]: row[1:] for row in model.objects.values_list("pk", *names)}, model)
        self.assertEqual(set(Template.objects.values_list("name", flat=True)), TEMPLATES | set(READY))
        self.assertFalse(Product.objects.filter(items=None).exclude(name="Once had one").exists())
        cable = Template.objects.get(name="Cable 2 m (Acme)")
        self.assertEqual(size(cable.image), (40, 30))
        event = AuditEvent.objects.get(action="upgrade.template", object_id=cable.pk)
        self.assertEqual(event.changes["usual location"], [None, "Store, Box 2"])
        self.assertEqual(SavedFilter.objects.get().query, "q=Cable+2+m")
        self.assertEqual(AuditEvent.objects.filter(action="upgrade.template").count(), len(TEMPLATES))
        self.sign_in(self.admin)
        paper = Product.objects.get(name="Paper A4")
        for path in ("/", "/items/", f"/models/{paper.pk}/", "/manage/packs/", "/manage/categories/"):
            self.assertEqual(self.client.get(path, follow=True).status_code, 200, path)
        self.assertEqual({a.product.name for a in find_alerts()} & {"Paper A4", "Toner"}, {"Toner"})
        made = setups.create_product(CLI, template=cable, category=cable.category)
        self.assertEqual((made.name, made.manufacturer, made.low_stock_at), ("Cable 2 m", "Acme", 0))

    @staticmethod
    def pk_of(part_number):
        return next(pk for pk, p in table(old_rows(), "product").items() if p["part_number"] == part_number)

    def test_the_backup_and_the_update_give_the_same(self):
        self.restore()
        first = [t for t in Template.objects.order_by("name").values("name", "details", "setup", "is_archived", "created_at")
                 if t["name"] in TEMPLATES]
        with mock.patch.object(archives, "EMPTY_TO_TEMPLATES", "0001_initial"):
            self.restore()  # as it was in 1.6, without this step
        self.assertEqual(Product.objects.filter(items=None).count(), len(TEMPLATES) + 1)
        TheMigration.migrate(self)
        self.assertEqual([t for t in Template.objects.order_by("name").values(
            "name", "details", "setup", "is_archived", "created_at") if t["name"] in TEMPLATES], first)

    def test_older_ones_get_the_ready_made_templates_too(self):
        setups.delete_template(CLI, Template.objects.get(name="Filament"))
        for version in ("1.2", "1.3"):
            self.restore(FIXTURES / f"inventory-{version}.zip")
            self.assertEqual(set(Template.objects.values_list("name", flat=True)), set(READY))
            self.assertTrue(Attribute.objects.filter(label="Color", kind="colour").exists())
            self.assertTrue(Product.objects.exists())

    def test_an_incomplete_one_changes_nothing(self):
        item = self.make_item()
        rows = [row for row in old_rows() if row["model"] != "inventory.category"]
        with mock.patch.object(archives, "read_inventory", return_value=(archives.read_inventory(OLD)[0], rows)), \
                self.assertRaisesMessage(ValidationError, "incomplete"):
            self.restore()
        self.assertEqual(Item.objects.get(), item)

    def test_there_and_back_with_everything_that_is_new(self):
        everything_new(self)
        setups.delete_template(CLI, Template.objects.get(name="Tool"))  # one that people don't want stays away
        services.create_product(CLI, name="Only an idea", category=self.category)
        before, files = everything(), contents()
        path = archives.export_inventory(CLI)
        self.addCleanup(lambda: path.unlink(missing_ok=True))
        for item in Item.objects.all():
            for loan in item.loans.open():
                services.give_back(CLI, loan)
            services.set_item_archived(CLI, item, False)
            services.delete_item(CLI, item)
        setups.save_template(CLI, name="Later")
        Attribute.objects.filter(label="Color").update(choices=[])
        for _ in range(2):
            archives.restore_inventory(CLI, path)
            after = everything()
            self.assertEqual(contents(), files)
            for name in before:
                self.assertEqual(no_files(after[name]), no_files(before[name]), name)
        self.assertTrue(Product.objects.filter(name="Only an idea").exists())  # only older backups take the step
        self.assertFalse(AuditEvent.objects.filter(action="upgrade.template").exists())

    def test_an_older_application_refuses_it(self):
        path = archives.export_inventory(CLI)
        self.addCleanup(lambda: path.unlink(missing_ok=True))
        known = archives._known_migrations("inventory") - {"0016_modular_items", "0017_ready_templates",
                                                           "0018_empty_models_to_templates"}
        with mock.patch.object(archives, "_known_migrations", return_value=known), \
                self.assertRaisesMessage(ValidationError, "newer version"):
            archives.restore_inventory(CLI, path)


def size(field):
    with field.open("rb") as stream:
        return Image.open(stream).size


def contents():
    """What is in every picture and file, by what it belongs to."""
    found = {}
    for model, field in ((Product, "image"), (Template, "image"), (Category, "image"), (archives.Attachment, "file")):
        for one in model.objects.exclude(**{field: ""}):
            with getattr(one, field).open("rb") as stream:
                found[model.__name__, one.pk] = hashlib.sha256(stream.read()).hexdigest()
    return found


def no_files(rows):
    return [{k: bool(v) if k in ("image", "file") else v for k, v in row.items()} if isinstance(row, dict) else row
            for row in rows]


def everything_new(case):
    """An inventory with something of all that came in 1.7."""
    counting = case.counted()
    case.counting = counting
    filament = setups.create_product(CLI, template=Template.objects.get(name="Filament"), name="PLA filament",
                                     category=counting, values={"Material": "PLA", "Diameter": "1.75 mm"}, image=picture())
    color = filament.own_attributes("version")[0].key
    green, white = (setups.version_for(CLI, filament, {color: c}) for c in ("Green", "White"))
    setups.update_version(CLI, white, low_stock_at=3, alert_on=False)
    spools = services.add_items(CLI, filament, stock=[(case.shelf, 5), (case.box, 2)], variant=green)[0]
    services.set_condition(CLI, spools, "used", 2, case.shelf)
    services.add_items(CLI, filament, stock=[(case.box, 1)], variant=white, condition="almost-empty")
    acid = setups.create_product(CLI, name="Acid", category=counting, setup={
        "batches": True, "expiry_days": 30, "check_days": 90, "alert": {"scope": "place", "at": 2}, "attributes": [
            {"label": "CAS number"}, {"label": "Opened on", "kind": "date", "level": "piece", "warn_days": 5}]},
        place=case.shelf)
    opened = acid.own_attributes("piece")[0].key
    services.add_items(CLI, acid, stock=[(case.shelf, 3)], batch="B|1", expires=timezone.localdate() + timedelta(days=9))
    services.add_items(CLI, acid, stock=[(case.shelf, 4)], batch="-2", extra={opened: "2026-01-02"})
    services.add_items(CLI, acid, stock=[(case.shelf, 1)])
    soap = setups.create_product(CLI, name="Soap", category=counting, setup={"tracking": "label"})
    services.add_items(CLI, soap, stock=[(case.shelf, 1), (case.box, 1)], condition="running-low")
    towels = setups.create_product(CLI, name="Towels", category=counting, setup={"tracking": "label"})
    services.set_condition(CLI, services.add_items(CLI, towels, stock=[(case.shelf, 1)])[0], "none")
    drills = setups.create_product(CLI, template=Template.objects.get(name="Device"), name="Drill", category=case.category)
    pieces = services.add_items(CLI, drills, stock=[(case.shelf, 3)], serials=["D-1"],
                                extra={drills.own_attributes("piece")[0].key: "2028-01-01"})
    services.set_condition(CLI, pieces[1], "to-be-repaired")
    services.take(CLI, pieces[0], case.shelf, 1, person="Noor", reason="Course")
    services.set_item_archived(CLI, pieces[2], True)
    case.make_item("Plain", 4, notes="'=quoted", manufacturer="شركة")
    services.add_items(CLI, setups.create_product(
        CLI, name="Gloves", category=counting, setup={"attributes": [
            {"label": "Size", "kind": "choice", "level": "version"}, {"label": "Color", "kind": "colour", "level": "version"}]}
        ),
        stock=[(case.box, 6)], variant=setups.version_for(CLI, Product.objects.get(name="Gloves"), {
            own.key: value for own, value in zip(Product.objects.get(name="Gloves").own_attributes("version"),
                                                 ("M", "Red, dark | matt"), strict=True)}))
    setups.save_template(CLI, name="With a picture", category=counting, details={"unit": "m"}, image=picture(), setup={
        "tracking": "pieces", "locks": ["tracking"], "check_days": 7})


# --- Packs ------------------------------------------------------------------------

GLOVES = {"name": "Gloves", "category": "Glassware", "settings": {
    "comes_back": True, "alert": {"scope": "version"},
    "conditions": [{"name": "New"}, {"name": "Worn", "counts": False}, {"name": "Torn", "stops": True}],
    "attributes": [{"label": "Material", "required": True}, {"label": "Size", "level": "version", "required": True}]},
    "values": {"Material": "Nitrile"}, "low_stock_at": 2, "versions": [
        "S", {"values": {"Size": "M"}, "low_stock_at": 5}, {"values": {"Size": "L"}, "alert_on": False}]}


def newer(**changes):
    return {**pack_data(), "format_version": 2, "attributes": [
        {"label": "Size", "kind": "choice", "choices": ["S", "M", "L"]}], "models": [copy.deepcopy(GLOVES)], **changes}


class NewerPacks(AppTestCase):
    def problems(self, **changes):
        with self.assertRaises(packs.PackError) as caught:
            packs.read_json(json.dumps(newer(**changes)))
        return "\n".join(caught.exception.messages)

    def model(self, **changes):
        return [{**copy.deepcopy(GLOVES), **changes}]

    def settings(self, **changes):
        return self.problems(models=self.model(settings={**copy.deepcopy(GLOVES["settings"]), **changes}))

    def test_strict(self):
        for found, part in (
                (self.settings(tracking="magic"), "models 1.settings.tracking: “magic” isn't one of"),
                (self.settings(comes_back="yes"), "models 1.settings.comes_back: must be true or false"),
                (self.settings(batches=1), "batches: must be true or false"),
                (self.settings(expiry_days=5), "needs “batches”"),
                (self.settings(check_days=-1), "check_days: must be a whole number from 0"),
                (self.settings(locks=["alert"]), "“locks” isn't known here"),
                (self.settings(alert={"scope": "place"}), "alert.scope: “place”"),
                (self.settings(alert={"at": 3}), "“at” isn't known here"),
                (self.settings(alert=5), "alert: must be an object"),
                (self.settings(conditions=[{"name": "A", "id": "x"}]), "“id” isn't known here"),
                (self.settings(conditions=[{"name": "A"}, {"name": "a"}]), "settings.conditions: “a” is in the list twice"),
                (self.settings(conditions=[{"name": "A", "meaning": "none"}]), "At least one condition label"),
                (self.settings(conditions=[{"name": f"L{n}"} for n in range(21)]), "The most is 20"),
                (self.settings(attributes=[{"label": "Size", "kind": "number", "level": "version"}]), "is of the kind choice"),
                (self.settings(attributes=[{"label": x, "level": "version"} for x in ("Size", "B", "C")]), "At most two"),
                (self.settings(attributes=[{"label": "Size", "warn_days": 3}]), "only for a date"),
                (self.problems(models=self.model(values={})), "models 1.values: “Material” must be filled in"),
                (self.problems(models=self.model(values={"Material": "x", "Size": "S"})), "“Size” isn't known here"),
                (self.problems(models=self.model(values={"Material": 5})), "must be text in quotes"),
                (self.problems(models=self.model(versions=["S", "s"])), "models 1.versions 2: “s” is in the list twice"),
                (self.problems(models=self.model(versions=[""])), "“Size” must be filled in"),
                (self.problems(models=self.model(versions=[{"values": {"Size": "S"}, "low_stock_at": True}])), "whole number"),
                (self.problems(models=self.model(versions=[f"v{n}" for n in range(301)])), "The most is 300"),
                (self.problems(models=self.model(versions=["a\u0000b"])), "invisible"),
                (self.problems(models=[{"name": "Tape", "category": "Glassware", "versions": ["S"]}]), "needs an attribute"),
                (self.problems(models=[{"name": "Soap", "category": "Glassware", "low_stock_at": 1, "settings": {
                    "tracking": "label"}}]), "doesn't go with"),
                (self.problems(models=[]), "“Size” isn't used by any"),
                (self.problems(attributes=[{"label": "Size", "kind": "text", "choices": ["S"]}]), "only for the kinds"),
                (self.problems(attributes=[{"label": "Size", "kind": "choice", "choices": [
                    {"name": "S", "colour": "gold"}]}]), "“gold” isn't one of"),
                (self.problems(templates=[{"name": "T", "details": {"quantity": "5"}}]), "“quantity” isn't known here"),
                (self.problems(templates=[{"name": "T"}, {"name": "t"}]), "in the list twice"),
                (self.problems(templates=[{"name": "T", "settings": {"locks": ["everything"]}}]), "locks: must be a list with"),
                (self.problems(templates=[{"name": "T", "settings": {"locks": [{}]}}]), "locks: must be a list with"),
                (self.problems(categories=[{"name": "Glassware", "details": [{"label": "A", "warn_days": 3}]}]),
                 "only for a date"),
                (self.problems(format_version=True), "reads 1 and 2"), (self.problems(format_version=3), "reads 1 and 2")):
            self.assertIn(part, found)

    def test_version_1_has_none_of_it(self):
        with self.assertRaises(packs.PackError) as caught:
            packs.check({**newer(), "format_version": 1})
        found = " ".join(caught.exception.messages)
        for word in ("attributes", "settings", "values", "versions"):
            self.assertIn(f"“{word}” isn't known here", found)

    def test_a_model_with_versions(self):
        content = packs.check(newer())
        packs.take_over(CLI, content, None, ["model-0"])
        gloves = Product.objects.get(name="Gloves")
        self.assertEqual((gloves.comes_back, gloves.alert_scope, gloves.low_stock_at, gloves.attribute_text),
                         (True, "version", 2, "Nitrile"))
        self.assertEqual([(c["name"], c["counts"], c["stops"]) for c in gloves.conditions],
                         [("New", True, False), ("Worn", False, False), ("Torn", True, True)])
        self.assertEqual({v.name: (v.low_stock_at, v.alert_on) for v in gloves.variants.all()},
                         {"S": (None, None), "M": (5, None), "L": (None, False)})
        self.assertEqual(gloves.items.count(), 0)  # only a suggestion
        self.assertEqual(packs.count_new(packs.plan(CLI, content)), 0)

    def test_a_newer_list_offers_the_new_versions(self):
        packs.take_over(CLI, packs.check(newer()), None, ["model-0"])
        data = newer(models=self.model(versions=["s", "M", "XL"], low_stock_at=9))
        packs.store(CLI, packs.check(data), {})
        self.sign_in(self.standard)
        page = self.client.get("/manage/pack/lab/")
        self.assertContains(page, "Add the new versions: <bdi>XL</bdi>")
        self.assertContains(page, "You already have all of this.")
        self.assertNotContains(page, 'value="versions-0" checked')
        page = self.client.post("/manage/pack/lab/", {"take": ["versions-0"]}, follow=True)
        self.assertContains(page, "Added 1 new version of models you had.")
        gloves = Product.objects.get(name="Gloves")
        self.assertEqual({v.name for v in gloves.variants.all()}, {"S", "M", "L", "XL"})
        self.assertEqual(gloves.low_stock_at, 2)  # the rest is left alone

    def test_what_was_there_before_versions_is_marked(self):
        glass = services.save_entry(CLI, Category, name="Glassware")
        for name in ("Gloves M", "Gloves, m", "M gloves"):
            product = services.create_product(CLI, name=name, category=glass)
            [entry] = packs.plan(CLI, packs.check(newer()))["models"]
            self.assertTrue(entry["similar"] and entry["can"], name)
            services.delete_product(CLI, product)
        self.assertFalse(packs.plan(CLI, packs.check(newer()))["models"][0]["similar"])

    def test_a_suggestion_that_became_a_template_is_here(self):
        """Somebody took over a pack in 1.6, updates, and opens the pack again."""
        data = pack_data(models=[{"name": "Beaker", "category": "Glassware", "brand": "Acme"}])
        content = packs.check(data)
        packs.store(CLI, content, {})
        packs.take_over(CLI, content, None, ["model-0"])
        TheMigration.migrate(self)
        self.assertFalse(Product.objects.exists())
        pack = packs.Pack.objects.get()
        self.assertEqual(packs.count_new(packs.plan(CLI, pack.content, pack)), 0)
        packs.store(CLI, packs.check({**data, "models": [*data["models"], {"name": "Flask", "category": "Glassware"}]}), {})
        self.assertEqual([e["can"] for e in packs.plan(CLI, packs.Pack.objects.get().content)["models"]], [False, True])
        packs.remove(CLI, packs.Pack.objects.get())
        self.assertTrue(Template.objects.filter(name="Beaker").exists())

    def test_a_pack_that_was_stored_by_1_6(self):
        lean = {"id": "old", "name": "Old", "version": "", "author": "", "description": "", "logos": [], "groups": [],
                "locations": [], "categories": [{"name": "Glassware", "icon": "beaker", "logo": "", "colour": "sky",
                                                 "tracking": "counted", "fields": {}, "details": [
                                                     {"label": "Due", "kind": "date", "required": False}]}],
                "models": [{"name": "Tube", "category": "Glassware", "brand": "", "model_number": "", "part_number": "",
                            "unit": "pcs", "description": "", "low_stock_at": 1}]}
        packs.Pack.objects.create(slug="old", name="Old", content=lean)
        self.sign_in(self.standard)
        self.assertContains(self.client.get("/manage/packs/"), "1 category, 1 model")
        self.assertEqual(json.loads(self.client.get("/manage/pack/old/download/").content)["format_version"], 1)
        self.client.post("/manage/pack/old/", {"take": ["model-0"]})
        self.assertEqual(Product.objects.get().low_stock_at, 1)

    def test_templates(self):
        data = newer(models=[], attributes=[{"label": "Color", "kind": "colour", "choices": [
            {"name": "Mint", "colour": "green"}, "Clear"]}], templates=[
            {"name": "Bottle", "category": "Glassware", "low_stock_at": 3, "details": {"brand": "Acme", "unit": "sets"},
             "settings": {"tracking": "counted", "attributes": [{"label": "Color", "level": "version"}], "locks": ["alert"]}},
            {"name": "Anything"}])
        packs.store(CLI, packs.check(data), {})
        self.sign_in(self.standard)
        self.assertContains(self.client.get("/manage/pack/lab/"), "permission to add templates")
        self.client.post("/manage/pack/lab/", {"take": ["template-0"]})
        self.assertFalse(Template.objects.filter(name="Bottle").exists())
        client = self.sign_in(self.manager, self.client_class())
        page = client.post("/manage/pack/lab/", {"take": ["template-0", "template-1"]}, follow=True)
        self.assertContains(page, "Added 1 category, 2 templates.")
        bottle = Template.objects.get(name="Bottle")
        self.assertEqual((bottle.category.name, bottle.details, bottle.setup["alert"]["at"], bottle.setup["locks"]),
                         ("Glassware", {"manufacturer": "Acme", "unit": "sets"}, 3, ["alert"]))
        self.assertEqual([c["name"] for c in bottle.setup["attributes"][0]["choices"]][:2], ["Mint", "Clear"])
        self.assertIn({"name": "Mint", "colour": "green"}, Attribute.objects.get(label="Color").choices)
        self.assertIsNone(Template.objects.get(name="Anything").category)
        self.assertEqual(packs.count_new(packs.plan(CLI, packs.check(data))), 0)

    def test_an_attribute_of_another_kind_is_said_before(self):
        Attribute.objects.filter(label="Size").delete()
        Attribute.objects.create(label="SIZE", kind="number")
        packs.store(CLI, packs.check(newer()), {})
        self.sign_in(self.standard)
        self.assertContains(self.client.get("/manage/pack/lab/"), "You already have an attribute “Size” of another kind")
        self.client.post("/manage/pack/lab/", {"take": ["model-0"]})
        self.assertFalse(Product.objects.exists())

    def test_share_and_add_somewhere_else(self):
        everything_new(self)
        self.sign_in(self.manager)
        answer = self.client.post("/manage/packs/share/", {"name": "All", "models": "on", "templates": "on"})
        self.assertEqual(json.loads(answer.content)["format_version"], 2)
        for secret in (b"Noor", b"D-1", b"B|1", b"2028-01-01", b"Store"):
            self.assertNotIn(secret, answer.content)
        content = packs.read_json(answer.content)
        self.assertEqual(packs.count_new(packs.plan(CLI, content)), 0)

        def picture_of(products):
            return {p.name: ({k: v for k, v in setups.setup_of(p).items() if k != "locks"}, setups._values(p), sorted(
                (v.name, v.low_stock_at, v.alert_on) for v in p.variants.all())) for p in products}
        before = picture_of(Product.objects.all())
        templates = {t.name: (str(t.category), t.details, setups._without_choices(t.setup), t.setup["locks"])
                     for t in Template.objects.all()}
        Loan.objects.all().delete()
        Item.objects.all().delete()
        Product.objects.all().delete()
        Template.objects.all().delete()
        Attribute.objects.all().delete()
        Category.objects.all().delete()
        packs.take_over(CLI, content, None, [e["key"] for part in packs.plan(CLI, content).values() for e in part])
        after = picture_of(Product.objects.all())
        self.assertEqual(before.keys(), after.keys())
        before["Acid"][0]["alert"]["scope"] = "total"  # the place itself isn't in a pack
        for name in before:
            for picture_ in (before, after):  # a list of choices can be in another order
                for own in picture_[name][0]["attributes"]:
                    own["choices"] = sorted(c["name"] for c in own["choices"])
            self.assertEqual(after[name], before[name], name)
        self.assertEqual({t.name: (str(t.category), t.details, setups._without_choices(t.setup), t.setup["locks"])
                          for t in Template.objects.all()}, templates)

    def test_the_file_of_a_pack_gives_the_same_pack(self):
        for content in (*packs.built_in().values(), packs.check(newer(templates=[{"name": "T", "settings": {
                "tracking": "label", "locks": ["tracking"], "check_days": 0}}]))):
            _, data = packs.download(content, None)
            self.assertEqual(packs.read_json(data), content, content["id"])
            self.assertEqual(json.loads(data)["format_version"], 2)

    def test_ready_packs_have_families(self):
        families = [m for pack in packs.built_in().values() for m in pack["models"] if m["versions"]]
        self.assertGreaterEqual(len(families), 15)
        with_labels = [m for pack in packs.built_in().values() for m in pack["models"] if m["settings"].get("conditions")]
        self.assertGreater(len(with_labels), 20)

    def test_nothing_is_half_added(self):
        content = packs.check(newer())
        with mock.patch.object(setups, "version_for", side_effect=ValidationError("no")), \
                self.assertRaisesMessage(packs.PackError, "Gloves: no"):
            packs.take_over(CLI, content, None, ["model-0"])
        self.assertFalse(Product.objects.exists() or Category.objects.filter(name="Glassware").exists())


# --- Spreadsheets -------------------------------------------------------------------

class Spreadsheets(AppTestCase):
    HEAD = "name,category,quantity,room,spot,version,condition,batch,expires,attributes,tracking\n"

    def load(self, *rows, head=HEAD, **more):
        return csv_io.import_csv(CLI, head + "".join(f"{row}\n" for row in rows), **more)

    def refused(self, message, *rows, **more):
        before = everything()
        with self.assertRaises(ValidationError) as caught:
            self.load(*rows, **more)
        self.assertIn(message, " ".join(caught.exception.messages))
        self.assertEqual(everything(), before)

    @staticmethod
    def export():
        out = io.StringIO()
        csv_io.export_csv(CLI, out)
        return out.getvalue()

    @staticmethod
    def amounts(**filters):
        return sorted((str(i), (i.condition_label or {}).get("name", ""), i.batch, str(i.expires or ""), i.serial_number,
                       i.notes, sorted((f.label, v) for f, v in i.extra_details()),
                       sorted((str(s.location), s.quantity) for s in i.stock.all()))
                      for i in Item.objects.active().filter(**filters).with_product())

    def test_there_and_back(self):
        everything_new(self)
        text = self.export()
        self.assertIn("Red, dark \\| matt", text)
        self.assertIn(",'-2,", text)
        self.assertIn("''=quoted", text)
        before = everything()
        result = csv_io.import_csv(CLI, text)
        self.assertEqual((result["created"], result["updated"]), (0, 0))
        self.assertEqual(everything(), before)
        self.assertEqual(csv_io.import_csv(CLI, text, create_missing=True)["unchanged"], result["rows"])
        self.assertEqual(everything(), before)

    def test_into_an_empty_inventory(self):
        everything_new(self)
        text, before = self.export(), self.amounts()
        values = {p.name: (setups._values(p), p.follow) for p in Product.objects.all()}
        Loan.objects.all().delete()
        Item.objects.all().delete()
        Product.objects.all().delete()
        Template.objects.all().delete()
        Attribute.objects.all().delete()
        csv_io.import_csv(CLI, text, create_missing=True)
        self.assertEqual({p.name: (setups._values(p), p.follow) for p in Product.objects.all()}, values)
        self.assertEqual([row[:6] + row[7:] for row in self.amounts()], [row[:6] + row[7:] for row in before])
        self.assertEqual([row[6] for row in self.amounts()], [row[6] for row in before])

    def test_versions_and_labels_need_create_missing(self):
        everything_new(self)
        row = "PLA filament,Cable ties,3,Store,Shelf A2"
        self.refused("has no version “Pink” yet", f"{row},Color: Pink,,,,,")
        self.refused("not by “Size”", f"{row},Size: M,,,,,", create_missing=True)
        self.refused("has no condition label “Usd”", f"{row},Green,Usd,,,,")
        self.refused("doesn't keep batches", f"{row},Green,,B1,,,")
        self.refused("has no attribute “Weight”", f"{row},Green,,,,Weight: 1 kg,")
        self.refused("must be a date", f"{row},Green,,,31/12/2027,,", create_missing=True)
        self.refused("doesn't belong in this column", f"{row},Green,,,,Color: Green,")
        self.refused("Write it as “Size: … | Color: …”", "Gloves,Cable ties,1,Store,Shelf A2,M,,,,,")
        self.refused("has no versions by “Size”", "Plain,Switches,1,Store,Shelf A2,Size: M,,,,,")
        self.refused("has no condition labels yet", "Plain,Switches,1,Store,Shelf A2,,Used,,,,", create_missing=True)
        self.load(f"{row},Color: Pink,Broken,B1,2030-01-01,Weight: 1 kg,", create_missing=True)
        self.assertIn(("PLA filament, Pink", "Broken", "B1", "2030-01-01", "", "", [], [("Store, Shelf A2", 3)]),
                      self.amounts(product__name="PLA filament"))
        self.assertEqual(setups._values(Product.objects.get(name="PLA filament")),
                         {"Material": "PLA", "Diameter": "1.75 mm", "Weight": "1 kg"})

    def test_each_kind_of_amount_is_changed_by_itself(self):
        everything_new(self)
        others = [a for a in self.amounts() if not a[0].startswith("PLA filament, Green")]
        self.load("PLA filament,Cable ties,9,Store,Shelf A2,Green,Used,,,,")
        self.assertEqual({(a[0], a[1]): dict(a[7]) for a in self.amounts(variant__name="Green")}, {
            ("PLA filament, Green", "Unused"): {"Store, Shelf A2": 3, str(self.box): 2},
            ("PLA filament, Green", "Used"): {"Store, Shelf A2": 9}})
        self.assertEqual([a for a in self.amounts() if not a[0].startswith("PLA filament, Green")], others)

    def test_an_old_file_never_guesses(self):
        """A file from before the model had versions doesn't say which one it means."""
        everything_new(self)
        head = "name,category,quantity,room,spot\n"
        self.refused("There are several amounts of “PLA filament”", "PLA filament,Cable ties,7,Store,Shelf A2", head=head)
        self.load("Acid,Cable ties,7,Store,Shelf A2", head=head)  # the plain one, without a batch
        self.assertEqual({a[2]: a[7] for a in self.amounts(product__name="Acid")}, {
            "": [("Store, Shelf A2", 7)], "B|1": [("Store, Shelf A2", 3)], "-2": [("Store, Shelf A2", 4)]})

    def test_the_first_time_that_a_file_says_which_version_it_is(self):
        item = self.make_item("Tape", 4, category=self.counted())
        self.load("Tape,Cable ties,5,Store,Shelf A2,Color: Red,,,,,", create_missing=True)
        self.assertEqual([(i.pk, str(i)) for i in Item.objects.all()], [(item.pk, "Tape, Red")])
        self.assertEqual(self.amounts()[0][7], [("Store, Shelf A2", 5)])

    def test_new_models(self):
        self.counted()
        self.refused("doesn't exist yet", "Tape,Cable ties,1,Store,Shelf A2,Shade: Red,,,,,")
        self.refused("Write “Red” as", "Tape,Cable ties,1,Store,Shelf A2,Red,,,,,")
        self.refused("isn't one of", "Tape,Cable ties,1,Store,Shelf A2,,,,,,maybe")
        self.refused("there twice", "Tape,Cable ties,1,Store,Shelf A2,,,,,Material: a | material: b,")
        self.load("Tape,Cable ties,1,Store,Shelf A2,Color: Red,,,,Material: Paper,counted",
                  "Tape,Cable ties,2,Store,Shelf A2,Color: Blue,,,,Material: Paper,counted")
        tape = Product.objects.get(name="Tape")
        self.assertEqual((tape.tracking, setups._values(tape), tape.items.count()), ("counted", {"Material": "Paper"}, 2))

    def test_only_a_label(self):
        self.counted()
        self.load("Soap,Cable ties,,Store,Shelf A2,,Running low,,,,label")
        soap = Item.objects.get(product__name="Soap")
        self.assertEqual((soap.condition, soap.stock.get().quantity), ("running-low", 1))
        self.load("Soap,Cable ties,12,Store,Shelf A2,,Exists,,,,")  # a file from when it was counted
        self.assertEqual((soap.condition_label["name"], soap.stock.get().quantity), ("Running low", 1))
        soap.refresh_from_db()
        self.assertEqual(soap.condition, "exists")
        self.refused("the quantity has to be 0", "Soap,Cable ties,1,Store,Shelf A2,,None,,,,")
        self.refused("room: This field is required", "Soap,Cable ties,,,,,Exists,,,,")
        self.refused("quantity: This field is required", "Tape,Cable ties,,Store,,,,,,,")
        self.load("Soap,Cable ties,,Store,Shelf A2,,None,,,,")
        soap.refresh_from_db()
        self.assertEqual((soap.condition, soap.stock.get().quantity), ("none", 0))
        self.assertEqual(csv_io.import_csv(CLI, self.export())["unchanged"], 1)

    def test_a_piece_gets_another_condition(self):
        everything_new(self)
        self.load("Drill,Switches,1,Store,Shelf A2,2,Broken", head="name,category,quantity,room,spot,piece,condition\n")
        self.assertEqual(Item.objects.get(product__name="Drill", number=2).condition, "broken")

    def test_the_export_of_1_6_goes_over_the_updated_inventory(self):
        archives.restore_inventory(CLI, OLD)
        before = self.amounts()
        text = (FIXTURES / "export-1.6.csv").read_text(encoding="utf-8-sig")
        result = csv_io.import_csv(CLI, text)
        self.assertEqual((self.amounts(), result["updated"], result["created"]), (before, 0, 0))
        self.assertEqual(result["unchanged"], result["rows"])

    def test_the_example_file_can_be_imported(self):
        self.sign_in(self.manager)
        text = self.client.get(reverse("import_template")).content.decode("utf-8-sig")
        self.assertEqual(csv_io.import_csv(CLI, text, create_missing=True)["created"], len(csv_io.EXAMPLES))
        self.assertEqual(set(Product.objects.get(name="Work gloves").variants.values_list("name", flat=True)), {"M", "L"})
        self.assertEqual(Item.objects.get(product__name="Hand soap").condition, "running-low")

    def test_cells_stay_text(self):
        for value in ("=1+1", "+1", "-1", "@x", "'=1+1", "''@x", "'plain", "a|b", "plain"):
            self.assertEqual(csv_io._unguard(csv_io._guard(value)), value)
            if value.lstrip("'")[0] in "=+-@":
                self.assertTrue(csv_io._guard(value).startswith("'"))
        self.assertEqual(csv_io._split(csv_io._join(["a|b", "c: d", "|"])), ["a|b", "c: d", "|"])

    def test_who_may(self):
        everything_new(self)
        with self.assertRaises(PermissionDenied):
            csv_io.import_csv(Actor.web(self.viewer), self.export())
        with self.assertRaises(PermissionDenied):  # adding attributes to the library is another permission
            person = self.make_user("importer", "view-only", extra=["inventory.import", "items.add", "items.edit"])
            csv_io.import_csv(Actor.web(person), self.HEAD + "Tape,Switches,0,,,,,,,Shade: x,\n", create_missing=True)


# --- The command line -----------------------------------------------------------------

class CommandLine(AppTestCase):
    def ctl(self, *args):
        out = io.StringIO()
        call_command("ctl", *args, stdout=out)
        return out.getvalue()

    def test_versions_and_conditions(self):
        everything_new(self)
        place = ("--room", "Store", "--spot", "Shelf A2")
        add = ("item", "add", "--name", "PLA filament", "--category", "Cable ties", *place)
        self.ctl(*add, "--quantity", "4", "--variant", "Color: White", "--condition", "used")
        item = Item.objects.get(variant__name="White", condition="used")
        shown = self.ctl("item", "show", str(item.pk))
        for part in ("White", "Used", "Material", "1.75 mm"):
            self.assertIn(part, shown)
        self.assertIn("Almost empty", self.ctl("item", "condition", str(item.pk), "almost empty", "--quantity", "1"))
        self.assertIn("Store, Box", self.ctl("item", "show", str(Item.objects.get(
            variant__name="White", condition="almost-empty").pk)))
        for args, message in (((*add, "--quantity", "1"), "Choose which version"),
                              (("item", "condition", str(item.pk), "Lost"), "has no condition label Lost. It has: Unused")):
            with self.assertRaisesMessage(CommandError, message):
                self.ctl(*args)
        soap = Item.objects.get(product__name="Soap")
        self.assertIn("None", self.ctl("item", "condition", str(soap.pk), "none"))
        self.assertFalse(soap.stock.filter(quantity__gt=0).exists())
