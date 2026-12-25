"""Finding things, what needs attention, the shopping list, and what reports say about versions and conditions."""
import csv
import io
from datetime import timedelta

from django.core.exceptions import PermissionDenied
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from audit.models import AuditEvent
from core.actor import Actor
from core.models import SiteSettings
from core.views import _shelves
from documents import reports
from documents import services as documents
from documents.forms import LabelForm, ReportForm
from inventory import services, setups
from inventory.alerts import find_alerts, find_dates, find_gone, find_stopped
from inventory.attention import collect, to_buy
from inventory.models import Category, Item, Location, Product, Template
from inventory.search import CANT_USE, attribute_choices, condition_choices, find_items, find_models

from .helpers import CLI
from .test_setups import ModularCase, label


class Stocked(ModularCase):
    """Filament in two colors, hammers, paper towels with only a label, and something nobody ever added."""

    def setUp(self):
        super().setUp()
        self.pla = self.filament(manufacturer="Acme", part_number="P-1")
        self.green, self.red = self.version(self.pla, "Green"), self.version(self.pla, "Red")
        self.greens = self.add(self.pla, 5, variant=self.green)
        self.reds = self.add(self.pla, 1, variant=self.red)
        self.hammer = setups.create_product(CLI, template=Template.objects.get(name="Tool"), name="Hammer",
                                            category=self.category)
        self.hammers = self.add(self.hammer, 3)
        self.towels = self.add(self.simple())
        self.new = services.create_product(CLI, name="Never seen", category=self.counting)

    def rows(self, actor=CLI):
        return {key: [str(getattr(row, "item", row)) for row in rows] for key, _, _, rows in collect(actor)}

    def key(self, attribute):
        return next(a.key for a in self.pla.own_attributes() if a.label == attribute)


class Catalogue(Stocked):
    def setUp(self):
        super().setUp()
        self.sign_in(self.standard)

    def test_what_was_never_added_is_hidden(self):
        page = self.client.get("/items/")
        self.assertNotContains(page, "Never seen")
        self.assertContains(page, "1 never added")
        self.assertContains(self.client.get("/items/?stock=never"), "Never seen")
        self.assertContains(self.client.get("/items/?q=never+seen"), "stock=never")
        self.assertEqual({*find_models(with_new=True)} - {*find_models()}, {self.new})
        self.assertIn(self.new.name, self.client.get("/items/export/").content.decode())
        self.assertNotIn(self.new.name, self.client.get("/items/export/?stock=in").content.decode())

    def test_what_ran_out_stays(self):
        services.update_item(CLI, self.hammers, stock=[(self.shelf, 0)])
        self.assertContains(self.client.get("/items/?q=hammer"), "We don&#x27;t have this")
        services.set_condition(CLI, self.towels, "none")
        self.assertContains(self.client.get("/items/?q=towels"), 'is-out" dir="auto">None<')
        for item in (self.greens, self.reds):
            services.update_item(CLI, item, stock=[(self.shelf, 0)])
        self.assertContains(self.client.get("/items/?q=pla"), 'is-out" dir="auto">Do not have<')

    def test_what_is_all_in_use_did_not_run_out(self):
        services.take(CLI, self.hammers, self.shelf, 3, person="Sam", reason="A shelf")
        setups.change_setup(CLI, self.hammer, {**setups.setup_of(self.hammer), "alert": {"at": 1}})
        self.assertNotContains(self.client.get("/items/?q=hammer"), "We don&#x27;t have this")
        alert, = find_alerts([self.hammer.pk])
        self.assertEqual((alert.left, alert.none), (0, False))

    def test_a_row_says_what_is_special(self):
        page = self.client.get("/items/?q=pla")
        lines = page.context["page"].object_list[0].lines
        self.assertEqual([(line.name, line.total, bool(line.alert)) for line in lines], [("Green", 5, False), ("Red", 1, True)])
        self.assertContains(page, "Material PLA")  # what is the same for all
        self.assertNotContains(page, "Unused</span>")  # the ordinary condition
        services.set_condition(CLI, self.greens, "used", 2, self.shelf)
        self.assertContains(self.client.get("/items/?q=pla"), "2 Used")
        self.assertContains(self.client.get("/items/?q=towels"), "Exists")
        services.update_item(CLI, self.reds, stock=[(self.shelf, 0)])
        self.assertContains(self.client.get("/items/?q=pla"), 'is-out" dir="auto">Do not have<')

    def test_nobody_counts_labels(self):
        self.assertContains(self.client.get("/items/?q=towels"), "<strong>0</strong> available")

    def test_filters(self):
        def found(**filters):
            return {str(i) for i in find_items(**filters)}
        color, material = self.key("Color"), self.key("Material")
        self.assertEqual(found(attribute=f"{color}:green"), {"PLA filament, Green"})
        self.assertEqual(found(attribute=f"{material}:PLA"), {"PLA filament, Green", "PLA filament, Red"})
        self.assertEqual(found(stock="low"), {"PLA filament, Red"})
        services.set_condition(CLI, self.hammers, "to-be-repaired", 1, self.shelf)
        self.assertEqual((found(condition=CANT_USE), found(condition="To be repaired")), ({"Hammer"}, {"Hammer"}))
        self.assertEqual(condition_choices()["stops"], True)
        self.assertIn("To be repaired", condition_choices(self.category.pk)["names"])
        self.assertNotIn("To be repaired", condition_choices(self.counting.pk)["names"])
        self.assertEqual(attribute_choices()["Color"], [(f"{color}:Green", "Green"), (f"{color}:Red", "Red")])
        self.assertNotIn("Color", attribute_choices(self.category.pk))
        page = self.client.get(f"/items/?attribute={color}:Green")
        self.assertContains(page, f'value="{color}:Green" selected')
        for wrong in ("x", "a:Green", "a1", "a1__x:1", "a99999999999:1"):
            self.assertEqual(self.client.get(f"/items/?attribute={wrong}").status_code, 200)

    def test_values_of_single_pieces(self):
        product = setups.create_product(CLI, setup={"tracking": "pieces", "attributes": [
            {"label": "Checked in", "kind": "yesno", "level": "piece"}, {"label": "Port", "level": "piece"}]},
            name="Radio", category=self.category)
        yes, port = product.own_attributes()
        radio = self.add(product, extra={yes.key: "yes", port.key: "9"})
        self.assertEqual(attribute_choices()["Checked in"], [(f"{yes.key}:yes", "Yes")])
        self.assertNotIn("Port", attribute_choices())
        self.assertEqual([*find_items(attribute=f"{yes.key}:yes")], [radio])

    def test_none_left_is_not_about_another_condition(self):
        services.set_condition(CLI, self.greens, "used", 2, self.shelf)
        services.take_out(CLI, self.shelf, self.greens, 3)
        self.assertEqual([*find_items(stock="out")], [])
        self.assertEqual(find_items(condition="Unused").count(), 1)  # the red one; the green ones are all used

    def test_searching(self):
        self.add(self.pla, 2, variant=self.green, batch="LOT-77", expires=timezone.localdate())
        for text in ("green", "pla green", "lot-77"):
            self.assertIn(self.pla, find_models(text=text), text)
        setups.update_version(CLI, self.red, {self.key("Color"): "Crimson"})
        self.assertEqual([*find_items(text="crimson")], [self.reds])

    def test_more_models_need_no_more_queries(self):
        def count():
            with CaptureQueriesContext(connection) as queries:
                self.client.get("/items/")
            return len(queries)
        count()
        before = count()
        for n in range(6):
            product = self.filament(manufacturer=f"Brand {n}")
            for color in ("Green", "Blue"):
                self.add(product, 1, variant=self.version(product, color))
        self.assertLessEqual(count(), before + 1)

    def test_categories_without_anything_are_hidden(self):
        empty = services.save_entry(CLI, Category, name="Empty drawer things")
        option = f">{empty.name}</option>"
        self.assertNotContains(self.client.get("/items/"), option)
        self.assertNotContains(self.client.get("/"), empty.name)
        self.assertContains(self.client.get(f"/items/?category={empty.pk}"), f'<option value="{empty.pk}" selected>')
        self.assertContains(self.client.get("/items/new/"), empty.name)
        self.assertContains(self.client.get("/manage/categories/"), empty.name)

    def test_the_shelves_show_the_label(self):
        shelf = next(s for s in _shelves() if s == self.counting)
        self.assertEqual({box["name"]: box.get("words") for box in shelf.boxes},
                         {"PLA filament": None, "Paper towels": "Exists"})
        self.assertEqual(shelf.units, 6)


class Attention(Stocked):
    def test_buy_and_gone(self):
        self.assertEqual(self.rows(), {"buy": ["PLA filament, Red"]})
        services.take_out(CLI, self.shelf, self.reds, 1)
        services.update_item(CLI, self.hammers, stock=[(self.shelf, 0)])  # it has no number to warn at
        self.assertEqual(self.rows(), {"none": ["PLA filament, Red", "Hammer"]})
        self.assertEqual([str(a) for a in to_buy()], ["Hammer", "PLA filament, Red"])
        setups.change_setup(CLI, self.hammer, {**setups.setup_of(self.hammer), "alert": {"on": False}})
        self.assertEqual(find_gone(find_alerts()), [])

    def test_archived_and_given_out_things_did_not_run_out(self):
        services.set_item_archived(CLI, self.hammers, True)
        self.assertNotIn("none", self.rows())
        services.set_item_archived(CLI, self.hammers, False)
        services.take(CLI, self.hammers, self.shelf, 3, person="Sam", reason="A shelf", for_good=True)
        self.assertNotIn("none", self.rows())

    def test_a_version_can_warn_by_itself(self):
        setups.change_setup(CLI, self.pla, {**setups.setup_of(self.pla),
                                            "alert": {"on": False, "at": 1, "scope": "version"}})
        self.assertEqual(find_alerts(), [])
        setups.update_version(CLI, self.red, alert_on=True)
        self.assertEqual([str(a) for a in find_alerts()], ["PLA filament, Red"])

    def test_refill_says_from_where(self):
        lab = services.save_entry(CLI, Location, room="Lab", spot="")
        drawer = services.save_entry(CLI, Location, room="Lab", spot="Drawer")
        services.put_in(CLI, drawer, self.hammers, 1)
        setups.change_setup(CLI, self.hammer, {**setups.setup_of(self.hammer), "alert": {"at": 2, "scope": "place"}}, place=lab)
        self.sign_in(self.viewer)
        page = self.client.get("/attention/")
        self.assertContains(page, "1 left")
        section = page.context["sections"][-1]
        self.assertEqual((section["key"], section["rows"][0].sources), ("refill", [(self.shelf, 3)]))

    def test_stopped_dates_and_checks(self):
        services.set_condition(CLI, self.hammers, "broken", 1, self.shelf)
        old = timezone.now() - timedelta(days=40)
        today = timezone.localdate()
        setups.change_setup(CLI, self.pla, {**setups.setup_of(self.pla), "batches": True, "expiry_days": 30, "check_days": 30})
        self.add(self.pla, 2, variant=self.green, batch="B1", expires=today + timedelta(days=5))
        self.add(self.pla, 2, variant=self.green, batch="B2", expires=today + timedelta(days=50))
        Item.objects.filter(pk=self.greens.pk).update(checked_at=old)
        rows = self.rows()
        self.assertEqual(rows["stopped"], ["Hammer"])
        self.assertEqual((rows["dates"], rows["unchecked"]), (["PLA filament, Green"], ["PLA filament, Green"]))
        self.sign_in(self.viewer)
        page = self.client.get("/attention/")
        for words in ("Broken", "Batch B1", "Not checked for a long time", f"/items/{self.greens.pk}/"):
            self.assertContains(page, words)
        self.assertNotContains(page, "/attention/shopping/")
        broken, = find_stopped()
        services.update_item(CLI, broken, stock=[(self.shelf, 0)])
        self.assertEqual(find_stopped(), [])

    def test_a_date_of_the_whole_model_and_of_one_piece(self):
        day = timezone.localdate().isoformat()
        for n in range(3):
            product = setups.create_product(CLI, setup={"tracking": "pieces", "attributes": [
                {"label": "Support until", "kind": "date", "warn_days": 9},
                {"label": "Warranty until", "kind": "date", "level": "piece", "warn_days": 9}]},
                values={"Support until": day}, name=f"Phone {n}", category=self.category)
            self.add(product, 2, extra={product.own_attributes("piece")[0].key: day})
        with self.assertNumQueries(5):
            found = find_dates()
        self.assertEqual(sorted((a.label, a.shared) for a in found),
                         [("Support until", True)] * 3 + [("Warranty until", False)] * 6)

    def test_things_of_a_colleague_are_not_shown(self):
        mine = self.add(self.hammer, 1, owner=self.standard)
        services.set_condition(CLI, mine, "broken")
        self.assertIn("stopped", self.rows(Actor.web(self.standard)))
        self.assertIn("stopped", self.rows(Actor.web(self.manager)))
        self.assertNotIn("stopped", self.rows(Actor.web(self.viewer)))

    def test_names_of_holders_stay_private(self):
        services.take(CLI, self.hammers, self.shelf, 1, person="Secret Sam", reason="A shelf")
        Item.objects.filter(pk=self.hammers.pk).update(checked_at=timezone.now() - timedelta(days=40))
        setups.change_setup(CLI, self.hammer, {**setups.setup_of(self.hammer), "check_days": 30})
        for user, seen in ((self.viewer, False), (self.manager, True)):
            page = self.sign_in(user, self.client_class()).get("/attention/").content.decode()
            self.assertIn(f"/items/{self.hammers.pk}/", page)
            self.assertEqual("Secret Sam" in page, seen)

    def test_the_dashboard_has_a_number(self):
        self.sign_in(self.viewer)
        page = self.client.get("/")
        self.assertContains(page, "Needs attention (1)")
        self.assertContains(page, "/attention/#buy")
        SiteSettings.objects.update(low_stock_enabled=False)
        self.assertContains(self.client.get("/"), "Nothing runs low")
        self.assertContains(self.client.get("/attention/"), "Everything is fine")


class Shopping(Stocked):
    def test_the_list_as_a_page_and_a_spreadsheet(self):
        services.update_product(CLI, self.pla, manufacturer="=cmd()")
        services.set_condition(CLI, self.towels, "running-low")
        self.sign_in(self.standard)
        page = self.client.get("/attention/shopping/")
        self.assertContains(page, "Open to print")
        response = self.client.get("/attention/shopping/csv/")
        rows = list(csv.DictReader(io.StringIO(response.content.decode("utf-8-sig"))))
        self.assertEqual([(r["What"], r["Version"], r["Left"], r["Warn at"], r["Brand"], r["Part number"]) for r in rows],
                         [("Paper towels", "", "Running low", "", "", ""),
                          ("PLA filament", "Red", "1 pcs", "1", "'=cmd()", "P-1")])
        self.assertEqual(AuditEvent.objects.latest("pk").action, "inventory.exported")

    def test_who_may(self):
        for make in (documents.make_shopping_list, lambda actor: documents.write_shopping_csv(actor, io.StringIO())):
            with self.assertRaises(PermissionDenied):
                make(Actor.web(self.viewer))

    def test_nothing_to_buy(self):
        self.add(self.pla, 5, variant=self.red)
        self.sign_in(self.standard)
        for address in ("/attention/shopping/", "/attention/shopping/csv/"):
            self.assertContains(self.client.get(address, follow=True), "nothing to buy")


class Printed(Stocked):
    def build(self, items, **options):
        return reports.build([i.pk for i in items], {**ReportForm.defaults(), **options}, CLI)[1]

    def cells(self, section):
        return [{key: value for key, _, value in row["cells"]} for row in section.rows]

    def test_versions_conditions_and_labels(self):
        used = services.set_condition(CLI, self.greens, "used", 2, self.shelf)
        section, = self.build([self.greens, used, self.reds, self.towels])
        rows = self.cells(section)
        self.assertEqual([(r["version"], r["quantity"], r["condition"]) for r in rows],
                         [("", "", "Exists"), ("Green", "3 pcs", "Unused"), ("Green", "2 pcs", "Used"),
                          ("Red", "1 pcs", "Unused")])
        self.assertEqual(section.units, 6)
        self.assertEqual(rows[1][f"x_{self.key('Material')}"], "PLA")

    def test_an_amount_at_zero(self):
        services.take_out(CLI, self.shelf, self.reds, 1)
        self.assertEqual(self.cells(self.build([self.reds])[0])[0]["condition"], "Do not have")

    def test_many_details_share_a_column(self):
        attributes = [{"label": f"Fact {n}"} for n in range(9)]
        product = setups.create_product(CLI, setup={"attributes": attributes}, name="Pump", category=self.category,
                                        values={f"Fact {n}": str(n) for n in range(9)})
        row, = self.cells(self.build([self.add(product)])[0])
        self.assertIn("Fact 8: 8", row["extra"])

    def test_the_low_stock_report_has_only_what_runs_low(self):
        self.sign_in(self.standard)
        self.client.post("/items/pick/", {"all": "1", "stock": "low", "then": "report"})
        self.assertEqual(self.client.session["report_items"], [self.reds.pk])

    def test_paper_labels(self):
        item = self.add(self.pla, 1, variant=self.green, batch="B7", expires=timezone.localdate())
        made = documents._item_label(item, LabelForm.defaults()["show"])
        self.assertEqual(made["name"], "PLA filament, Green")
        self.assertIn("Batch B7, Expires", made["details"][0])
        self.assertNotIn("Unused", made["details"])
        self.assertIn("Unused", documents._item_label(item, ["condition"])["details"])


class Conflicts(ModularCase):
    def test_labels_with_the_same_name_and_another_id(self):
        first = setups.create_product(CLI, setup={"conditions": [label("New"), label("Old")]}, name="A one",
                                      category=self.counting)
        setup = setups.setup_of(first)
        setup["conditions"][1]["name"] = "Worn"
        setups.change_setup(CLI, first, setup)
        second = setups.create_product(CLI, setup={"conditions": [label("New"), label("Worn")]}, name="B two",
                                       category=self.counting)
        items = [services.set_condition(CLI, self.add(p, 2), key) for p, key in ((first, "old"), (second, "worn"))]
        self.assertEqual({*find_items(condition="Worn")}, {*items})
        self.assertEqual(Product.objects.listed().count(), 2)
