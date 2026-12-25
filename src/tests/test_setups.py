from django.core.exceptions import PermissionDenied, ValidationError
from django.test import SimpleTestCase

from accounts.models import Capability, User
from audit.models import AuditEvent
from core.actor import Actor
from inventory import services, setups
from inventory.alerts import BUY, REFILL, find_alerts
from inventory.models import Attribute, Item, Loan, Location, Product, Stock, Template
from inventory.ready_templates import READY

from .helpers import CLI, AppTestCase


def label(name, meaning="fine", **more):
    return {"name": name, "meaning": meaning, **more}


class SetupRules(SimpleTestCase):
    def test_an_empty_setup_is_complete(self):
        setup = setups.clean_setup({})
        self.assertEqual((setup["tracking"], setup["conditions"], setup["alert"]),
                         ("", [], {"on": True, "at": None, "scope": "total"}))
        self.assertEqual(setups.clean_setup(setup), setup)

    def test_ready_made_templates_are_written_out(self):
        for name, setup in READY.items():
            with self.subTest(name):
                self.assertEqual(setups.clean_setup(setup), setup)

    def test_each_wrong_part_is_named(self):
        for part, wrong in [
                ("tracking", "magic"), ("alert", {"at": -1}), ("alert", {"scope": "moon"}), ("check_days", "soon"),
                ("conditions", [label("")]), ("conditions", [label("Used"), label("used")]),
                ("conditions", [label("Low", "low")]),
                ("conditions", "text"), ("attributes", [{"label": "Size", "kind": "magic"}]),
                ("attributes", [{"label": x, "level": "version"} for x in "abc"])]:
            with self.subTest(part, wrong=wrong), self.assertRaises(ValidationError) as caught:
                setups.clean_setup({part: wrong})
            self.assertIn(part, caught.exception.message_dict)

    def test_only_a_label_gets_simple_labels_and_needs_one_for_none(self):
        setup = setups.clean_setup({"tracking": "label", "alert": {"at": 3}})
        self.assertEqual([c["meaning"] for c in setup["conditions"]], ["fine", "low", "none"])
        self.assertIsNone(setup["alert"]["at"])
        with self.assertRaises(ValidationError):
            setups.clean_setup({"tracking": "label", "conditions": [label("Here")]})

    def test_a_renamed_label_keeps_its_id(self):
        first = setups.clean_setup({"conditions": [label("Used")]})["conditions"][0]
        again = setups.clean_setup({"conditions": [{**first, "name": "Opened"}, label("Used")]})["conditions"]
        self.assertEqual([c["id"] for c in again], ["used", "used-2"])


class ModularCase(AppTestCase):
    def setUp(self):
        self.counting = self.counted()

    def filament(self, **more):
        return setups.create_product(CLI, template=Template.objects.get(name="Filament"), name="PLA filament",
                                     category=self.counting, values={"Material": "PLA"}, **more)

    def version(self, product, color):
        key = product.own_attributes("version")[0].key
        return setups.version_for(CLI, product, {key: color})

    def add(self, product, quantity=1, place=None, **values):
        return services.add_items(CLI, product, stock=[(place or self.shelf, quantity)], **values)[0]

    def simple(self):
        return setups.create_product(CLI, setup={"tracking": "label"}, name="Paper towels", category=self.counting)


class Templates(ModularCase):
    def test_a_model_from_a_template_has_a_copy_of_its_settings(self):
        template = Template.objects.get(name="Filament")
        product = self.filament()
        self.assertEqual(setups._changed_parts(template.setup, setups.setup_of(product)), set())
        self.assertEqual(product.attribute_text, "PLA")
        setups.save_template(CLI, template, setup={**template.setup, "conditions": []})
        self.assertEqual(len(Product.objects.get(pk=product.pk).conditions), 4)
        self.assertEqual(template.products.count(), 1)

    def test_a_required_attribute_is_asked_for(self):
        with self.assertRaises(ValidationError) as caught:
            setups.create_product(CLI, template=Template.objects.get(name="Filament"), name="PLA", category=self.counting)
        self.assertIn("value:Material", caught.exception.message_dict)
        self.assertFalse(Product.objects.exists())

    def test_locked_settings(self):
        template = setups.save_template(CLI, name="Fixed", setup={
            "tracking": "counted", "alert": {"at": 2}, "locks": ["alert"]})
        standard, manager = Actor.web(self.standard), Actor.web(self.manager)
        with self.assertRaises(ValidationError):
            setups.create_product(standard, template=template, name="Tape", category=self.counting,
                                  setup={"tracking": "counted", "alert": {"at": 9}})
        product = setups.create_product(standard, template=template, name="Tape", category=self.counting)
        self.assertEqual((product.locks, product.low_stock_at), (["alert"], 2))
        setup = setups.setup_of(product)
        with self.assertRaises(ValidationError):
            setups.change_setup(standard, product, {**setup, "alert": {"at": 9}})
        with self.assertRaises(ValidationError):
            services.update_product(standard, product, low_stock_at=9)
        setups.change_setup(standard, product, {**setup, "check_days": 30, "locks": []})
        product.refresh_from_db()
        self.assertEqual((product.check_days, product.locks), (30, ["alert"]))
        setups.change_setup(manager, product, {**setup, "alert": {"at": 9}})
        product.refresh_from_db()
        self.assertEqual(product.low_stock_at, 9)

    def test_managing_needs_the_permission(self):
        actor, template = Actor.web(self.standard), Template.objects.first()
        for call in (lambda: setups.save_template(actor, name="X", setup={}), lambda: setups.clone_template(actor, template),
                     lambda: setups.set_template_archived(actor, template, True),
                     lambda: setups.delete_template(actor, template)):
            with self.assertRaises(PermissionDenied):
                call()

    def test_clone_archive_and_delete(self):
        template, product = Template.objects.get(name="Filament"), self.filament()
        self.assertEqual([setups.clone_template(CLI, template).name for _ in range(2)],
                         ["Filament (copy)", "Filament (copy) 2"])
        self.assertTrue(setups.set_template_archived(CLI, template, True).is_archived)
        setups.delete_template(CLI, template)
        product.refresh_from_db()
        self.assertIsNone(product.template)
        self.assertEqual(len(product.conditions), 4)

    def test_somebody_else_changed_it(self):
        template = Template.objects.first()
        setups.save_template(CLI, template, name="Other", expected_version=template.version)
        with self.assertRaises(ValidationError):
            setups.save_template(CLI, template, name="Mine", expected_version=template.version)

    def test_saving_a_model_as_a_template(self):
        actor = Actor.web(self.standard)
        plain = services.create_product(CLI, name="Plain", category=self.counting)
        self.assertIsNone(setups.template_from(actor, plain))
        self.assertIsNone(setups.template_from(actor, self.filament()))  # the same one exists
        own = setups.create_product(CLI, setup={"check_days": 90}, name="Ladder", category=self.counting)
        template = setups.template_from(actor, own)
        self.assertEqual((template.name, template.category, template.details), ("Ladder", self.counting, {}))
        self.assertIsNone(setups.template_from(actor, own))

    def test_only_shared_details_are_kept(self):
        template = setups.save_template(CLI, name="Tape", details={"manufacturer": "Acme", "serial_number": "1", "quantity": 9})
        self.assertEqual(template.details, {"manufacturer": "Acme"})
        product = setups.create_product(CLI, template=template, name="Duct tape", category=self.counting)
        self.assertEqual(product.manufacturer, "Acme")


class Attributes(ModularCase):
    def test_a_new_one_needs_the_permission_and_an_old_one_does_not(self):
        self.viewer.extra_capabilities.set(Capability.objects.filter(code="items.edit"))
        editor = Actor.web(User.objects.get(pk=self.viewer.pk))
        product, row = self.simple(), {"label": "Voltage", "kind": "number", "level": "item"}
        setup = {**setups.setup_of(product), "attributes": [row]}
        with self.assertRaises(PermissionDenied):
            setups.change_setup(editor, product, setup)
        setups.change_setup(Actor.web(self.manager), product, setup, values={"Voltage": "12"})
        product = setups.change_setup(editor, product, setup, values={"voltage": "24"})
        self.assertEqual(setups._values(product), {"Voltage": "24"})
        with self.assertRaises(ValidationError):
            setups.change_setup(CLI, product, setup, values={"Voltage": "a lot"})

    def test_the_same_name_with_another_kind(self):
        with self.assertRaises(ValidationError):
            setups.change_setup(CLI, self.simple(), {"attributes": [{"label": "color", "kind": "number"}]})

    def test_a_new_value_joins_the_list(self):
        product = self.filament()
        self.version(product, "Turquoise")
        self.assertIn("Turquoise", [c["name"] for c in Attribute.objects.get(label="Color").choices])

    def test_what_was_filled_in_survives_switching_off(self):
        product = setups.create_product(CLI, setup={"tracking": "pieces", "attributes": [
            {"label": "Port", "level": "piece"}]}, name="Switch", category=self.counting)
        key = product.own_attributes()[0].key
        item = self.add(product, extra={key: "9"})
        self.assertEqual(item.extra, {key: "9"})
        setup = setups.setup_of(product)
        setups.change_setup(CLI, product, {**setup, "attributes": []})
        item = Item.objects.get(pk=item.pk)
        self.assertEqual(item.extra_details(), [])
        services.update_item(CLI, item, notes="Changed")
        setups.change_setup(CLI, product, setup)
        self.assertEqual([v for _, v in Item.objects.get(pk=item.pk).extra_details()], ["9"])


class Versions(ModularCase):
    def test_each_has_its_own_amount(self):
        product = self.filament()
        with self.assertRaises(ValidationError):
            self.add(product)
        green, red = self.version(product, "green"), self.version(product, "Red")
        self.assertEqual(green.name, "Green")
        one, two = self.add(product, 3, variant=green), self.add(product, 2, variant=red)
        again = self.add(product, 5, variant=green)
        self.assertEqual((one.pk, str(one)), (again.pk, "PLA filament, Green"))
        self.assertNotEqual(one.pk, two.pk)
        self.assertEqual(one.stock.get().quantity, 8)
        self.assertEqual(self.version(product, "GREEN"), green)

    def test_the_attribute_stays_while_there_are_versions(self):
        product = self.filament()
        green = self.version(product, "Green")
        with self.assertRaises(ValidationError):
            setups.change_setup(CLI, product, {**setups.setup_of(product), "attributes": []}, values={})
        setups.delete_version(CLI, green)
        setups.change_setup(CLI, product, {**setups.setup_of(product), "attributes": []})

    def test_a_used_version_is_not_deleted(self):
        product = self.filament()
        green = self.version(product, "Green")
        self.add(product, variant=green)
        with self.assertRaises(ValidationError):
            setups.delete_version(CLI, green)

    def test_combining_similar_models(self):
        products = [services.create_product(CLI, name=f"PLA {c}", category=self.counting, low_stock_at=n)
                    for n, c in enumerate(("Green", "Red"), 1)]
        items = [self.add(p, 4) for p in products]
        together = setups.combine(CLI, products[0], products[1:], "Color", dict(zip([p.pk for p in products], ["Green", "Red"],
                                                                                    strict=True)), kind="colour")
        self.assertFalse(Product.objects.filter(pk=products[1].pk).exists())
        self.assertEqual({i.pk: i.variant.name for i in together.items.all()}, {items[0].pk: "Green", items[1].pk: "Red"})
        self.assertEqual(together.alert_scope, "version")
        self.assertEqual({v.name: v.low_stock_at for v in together.variants.all()}, {"Green": None, "Red": 2})


class Conditions(ModularCase):
    def setUp(self):
        super().setUp()
        self.product = self.filament()
        self.green = self.version(self.product, "Green")
        self.item = self.add(self.product, 5, variant=self.green)

    def test_some_of_an_amount(self):
        self.assertEqual(self.item.condition, "unused")
        used = services.set_condition(CLI, self.item, "used", 2, self.shelf)
        self.assertNotEqual(used.pk, self.item.pk)
        self.assertEqual((used.variant, used.stock.get().quantity, self.item.stock.get().quantity), (self.green, 2, 3))
        self.assertEqual(services.set_condition(CLI, self.item, "used", 1, self.shelf).pk, used.pk)
        self.assertEqual(Stock.objects.filter(item=used).get().quantity, 3)
        for wrong in (0, 99, -1):
            with self.subTest(wrong), self.assertRaises(ValidationError):
                services.set_condition(CLI, self.item, "used", wrong, self.shelf)
        with self.assertRaises(ValidationError):
            services.set_condition(CLI, self.item, "nonsense", 1, self.shelf)

    def test_all_of_them_keeps_the_record(self):
        self.assertEqual(services.set_condition(CLI, self.item, "used", 5, self.shelf).pk, self.item.pk)
        self.assertEqual(Item.objects.count(), 1)

    def test_viewers_may_not(self):
        with self.assertRaises(PermissionDenied):
            services.set_condition(Actor.web(self.viewer), self.item, "used", 1, self.shelf)

    def test_used_ones_do_not_count_for_the_alert(self):
        self.assertEqual(find_alerts(), [])
        services.set_condition(CLI, self.item, "used", 4, self.shelf)
        alert, = find_alerts()
        self.assertEqual((alert.left, alert.at, str(alert), alert.none), (1, 1, "PLA filament, Green", False))
        setups.update_version(CLI, self.green, alert_on=False)
        self.assertEqual(find_alerts(), [])

    def test_a_deleted_label_falls_back(self):
        services.set_condition(CLI, self.item, "used")
        setup = setups.setup_of(self.product)
        setups.change_setup(CLI, self.product, {**setup, "conditions": [c for c in setup["conditions"] if c["id"] != "used"]})
        self.item.refresh_from_db()
        self.assertEqual(self.item.condition, "unused")

    def test_a_label_that_stops_taking(self):
        product = setups.create_product(CLI, template=Template.objects.get(name="Tool"), name="Hammer", category=self.counting)
        hammer = self.add(product, 3)
        services.set_condition(CLI, hammer, "to-be-repaired")
        with self.assertRaisesMessage(ValidationError, "To be repaired"):
            services.take(Actor.web(self.standard), hammer, self.shelf, 1, holder=self.standard, reason="A shelf")
        services.set_condition(CLI, hammer, "good")
        services.take(Actor.web(self.standard), hammer, self.shelf, 1, holder=self.standard, reason="A shelf")
        self.assertEqual(Loan.objects.open().count(), 1)  # hammers come back


class OnlyALabel(ModularCase):
    def setUp(self):
        super().setUp()
        self.towels = self.add(self.simple(), 40)

    def amount(self):
        return self.towels.stock.get().quantity

    def test_nobody_counts(self):
        self.assertEqual((self.amount(), self.towels.condition), (1, "exists"))
        with self.assertRaises(ValidationError):
            services.take(CLI, self.towels, self.shelf, 1, person="Sam")
        with self.assertRaises(ValidationError):
            services.adjust_stock(CLI, self.towels, self.shelf, 1)

    def test_running_low_and_none(self):
        services.set_condition(CLI, self.towels, "running-low")
        self.assertEqual([(a.none, a.at) for a in find_alerts()], [(False, None)])
        services.set_condition(CLI, self.towels, "none")
        self.assertEqual((self.amount(), find_alerts()[0].none), (0, True))
        services.set_condition(CLI, self.towels, "exists")
        self.assertEqual((self.amount(), find_alerts()), (1, []))

    def test_putting_and_adding(self):
        services.set_condition(CLI, self.towels, "none")
        services.put_in(CLI, self.shelf, self.towels, 1)
        self.towels.refresh_from_db()
        self.assertEqual((self.amount(), self.towels.condition), (1, "exists"))
        again = self.add(self.towels.product, 3, place=self.box)
        self.assertEqual((again.pk, again.stock.count()), (self.towels.pk, 2))

    def test_from_a_count_to_a_label(self):
        product = services.create_product(CLI, name="Napkins", category=self.counting)
        item, empty = self.add(product, 9), self.add(product, 0, place=self.box, batch="B")
        setups.change_setup(CLI, product, {"tracking": "label"})
        item.refresh_from_db()
        self.assertEqual((item.stock.get(location=self.shelf).quantity, item.condition), (1, "exists"))
        self.assertTrue(empty)
        pieces = self.make_pieces(2)
        with self.assertRaises(ValidationError):
            setups.change_setup(CLI, pieces[0].product, {"tracking": "label"})


class PlaceAlerts(ModularCase):
    def test_refill_or_buy(self):
        product = services.create_product(CLI, name="Gloves", category=self.counting)
        lab = services.save_entry(CLI, Location, room="Lab", spot="")
        drawer = services.save_entry(CLI, Location, room="Lab", spot="Drawer")
        with self.assertRaises(ValidationError):
            setups.change_setup(CLI, product, {"alert": {"at": 2, "scope": "place"}})
        setups.change_setup(CLI, product, {"alert": {"at": 2, "scope": "place"}}, place=lab)
        item = self.add(product, 10)
        self.assertEqual([(a.kind, a.left, a.place) for a in find_alerts()], [(REFILL, 0, lab)])
        services.put_in(CLI, drawer, item, 3)
        self.assertEqual(find_alerts(), [])
        services.update_item(CLI, item, stock=[(drawer, 1)])
        self.assertEqual([a.kind for a in find_alerts()], [BUY])

    def test_changes_are_in_the_log(self):
        product = services.create_product(CLI, name="Gloves", category=self.counting)
        setups.change_setup(CLI, product, {"check_days": 30, "conditions": [label("Clean")]})
        event = AuditEvent.objects.filter(action="product.setup").latest("pk")
        self.assertEqual(event.changes, {"check every (days)": [None, 30], "condition labels": [[], ["Clean"]]})
