"""Adding, seeing and using things that have versions, condition labels, batches, or only a label."""
from django.core.exceptions import ValidationError
from django.db import connection
from django.test.utils import CaptureQueriesContext

from inventory import services, setups
from inventory.forms import value_name
from inventory.models import Attribute, Category, Item, Loan, Product, Template, Variant

from .helpers import CLI, AppTestCase


class ModularPages(AppTestCase):
    def setUp(self):
        self.counting = self.counted()
        self.template = Template.objects.get(name="Filament")
        self.sign_in(self.standard)

    def filament(self, **colours):
        product = setups.create_product(CLI, template=self.template, name="PLA filament", category=self.counting,
                                        values={"Material": "PLA"})
        key = product.own_attributes("version")[0].key
        for colour, quantity in colours.items():
            variant = setups.version_for(CLI, product, {key: colour})
            services.add_items(CLI, product, stock=[(self.shelf, quantity)] if quantity else [], variant=variant)
        return product

    def towels(self, *places):
        product = setups.create_product(CLI, setup={"tracking": "label"}, name="Paper towels", category=self.counting)
        return services.add_items(CLI, product, stock=[(place, 1) for place in places or [self.shelf]])[0]

    def add(self, **data):
        return self.client.post("/items/new/", {
            "name": "PETG", "category": self.counting.pk, "model": "new", "template": "", "filled_from": "",
            "stock-TOTAL_FORMS": 1, "stock-INITIAL_FORMS": 0, "stock-0-location": self.shelf.pk,
            "stock-0-quantity": 1, **data})

    def quantity(self, item, place=None):
        return item.stock.get(location=place or self.shelf).quantity


class Adding(ModularPages):
    def from_template(self, **data):
        return self.add(**{"template": self.template.pk, value_name("Material"): "PETG", value_name("Color"): "green", **data})

    def test_the_first_step_shows_what_there_is_and_what_could_be(self):
        self.make_item("Zip tie", 4, category=self.counting)
        services.create_product(CLI, name="Velcro", category=self.counting)
        setups.save_template(CLI, name="Cable clip", category=self.counting, setup={})
        old = setups.save_template(CLI, name="Old one", category=self.counting, setup={})
        setups.set_template_archived(CLI, old, True)
        self.assertNotContains(self.client.get("/items/new/"), "What are you adding?")
        page = self.client.get(f"/items/new/?category={self.counting.pk}&place={self.box.pk}")
        text = page.content.decode()
        self.assertNotIn("Old one", text)
        order = [text.index(words) for words in (
            "In your list already", "Zip tie", "You have <strong>4", "Not in your list yet", "Velcro", "Cable clip")]
        self.assertEqual(order, sorted(order))
        self.assertIn(f"place={self.box.pk}", text)
        for word in ("emplate</", "odel</", "ersion</"):
            self.assertNotIn(word, text)

    def test_a_name_that_is_there_already_adds_to_it(self):
        item = self.make_item("Zip tie", 4, category=self.counting)
        page = self.client.get(f"/items/new/?category={self.counting.pk}&name=ZIP+tie&start=1")
        self.assertContains(page, "Adding more of")
        self.assertContains(page, f'name="model" value="{item.product_id}"')
        page = self.client.get(f"/items/new/?category={self.counting.pk}&name=&start=1")
        self.assertContains(page, "Type what it is, or choose one below.")
        self.assertContains(self.client.get(f"/items/new/?category={self.counting.pk}&name=Clip&start=1"),
                            "Starting something new")
        self.add(name="zip TIE", **{"stock-0-quantity": 2})
        self.assertEqual((Product.objects.count(), self.quantity(item)), (1, 6))

    def test_two_with_the_same_name(self):
        for brand in "AB":
            services.create_product(CLI, name="Tie", manufacturer=brand, category=self.counting)
        self.assertContains(self.client.get(f"/items/new/?category={self.counting.pk}&name=tie&start=1"), "more than one")
        services.save_entry(CLI, Category, self.counting, need_manufacturer="required")
        page = self.client.get(f"/items/new/?category={self.counting.pk}&name=Tie&start=1")
        self.assertContains(page, 'name="manufacturer"')
        self.assertContains(self.add(name="Tie"), "Say the brand.")
        self.add(name="Tie", manufacturer="C")
        self.assertEqual(Product.objects.filter(name="Tie").count(), 3)

    def test_a_template_as_a_start(self):
        page = self.client.get(f"/items/new/?template={self.template.pk}&category={self.counting.pk}")
        self.assertContains(page, value_name("Material"))
        self.assertContains(page, "From the template <bdi>Filament</bdi>")
        self.assertEqual(self.client.get("/items/new/?template=x&model=99999999&version=é").status_code, 200)
        response = self.from_template(condition="Used", **{"stock-0-quantity": 3})
        item = Item.objects.get()
        self.assertRedirects(response, f"/items/{item.pk}/")
        self.assertEqual((str(item), item.condition, self.quantity(item), item.product.attribute_text, item.product.template),
                         ("PETG, Green", "used", 3, "PETG", self.template))
        self.from_template(low_stock_at=5, name="ABS")
        self.assertEqual(Product.objects.get(name="ABS").low_stock_at, 5)
        self.assertFalse(Template.objects.filter(name__in=["PETG", "ABS"]).exists())  # nobody asked for one

    def test_what_is_missing_is_said_at_the_field(self):
        for data, name in ({value_name("Material"): ""}, "Material"), ({value_name("Color"): ""}, "Color"):
            with self.subTest(name):
                page = self.from_template(**data)
                self.assertTrue(page.context["form"][value_name(name)].errors)
                self.assertFalse(Product.objects.exists())

    def test_nothing_without_a_place_and_a_number(self):
        for place, number, words in (("", "", ["Choose where they are.", "Say how many."]),
                                     (self.shelf.pk, "", ["Say how many."]), ("", 3, ["Choose where they are."]),
                                     (self.shelf.pk, 0, ["Use a number, such as 3."]),
                                     (self.shelf.pk, "many", ["Use a number, such as 3."])):
            page = self.add(notes="Typed before", **{"stock-0-location": place, "stock-0-quantity": number})
            for text in [*words, "Typed before"]:
                self.assertContains(page, text)
        self.assertFalse(Product.objects.exists())

    def test_the_number_to_warn_at(self):
        self.add(name="Ladder", low_stock_at=2)
        product = Product.objects.get()
        self.assertEqual((product.low_stock_at, product.alert_scope), (2, "total"))
        self.add(model=product.pk, low_stock_at=5, notes="")
        product.refresh_from_db()
        self.assertEqual(product.low_stock_at, 5)
        self.template = setups.save_template(CLI, self.template, setup={**self.template.setup, "locks": ["alert"]})
        self.assertNotContains(self.client.get(f"/items/new/?template={self.template.pk}&category={self.counting.pk}"),
                               'name="low_stock_at"')
        self.from_template(low_stock_at=9)
        self.assertEqual(Product.objects.get(name="PETG").low_stock_at, 1)

    def test_a_category_with_templates_is_not_deleted(self):
        setups.save_template(CLI, name="Own one", category=self.counting, setup={})
        with self.assertRaisesMessage(ValidationError, "used by templates"):
            services.delete_entry(CLI, self.counting)

    def test_more_of_something_with_versions(self):
        product, color = self.filament(Green=2), value_name("Color")
        page = self.client.get(f"/items/new/?model={product.pk}&version={Variant.objects.get().pk}")
        self.assertContains(page, f'name="{color}" value="Green" checked')
        self.assertContains(self.add(model=product.pk), "Say the color.")
        self.add(model=product.pk, **{color: "Green"})
        self.assertEqual(self.quantity(Item.objects.get()), 3)
        self.add(model=product.pk, **{color: "+", f"o{color[1:]}": "Red"})
        self.assertEqual(sorted(str(i) for i in Item.objects.all()), ["PLA filament, Green", "PLA filament, Red"])

    def test_only_a_label(self):
        template = Template.objects.get(name="Consumable")
        page = self.client.get(f"/items/new/?template={template.pk}&category={self.counting.pk}")
        for name in ("stock-0-quantity", "low_stock_at"):
            self.assertNotContains(page, f'name="{name}"')
        self.assertContains(page, "Running low")
        data = {"template": template.pk, "stock-0-quantity": ""}
        for name, condition, quantity in ("Soap", "running-low", 1), ("Bags", "none", 0):
            self.add(name=name, condition=condition.replace("-", " "), **data)
            item = Item.objects.get(product__name=name)
            self.assertEqual((item.condition, self.quantity(item)), (condition, quantity))

    def test_conditions_of_your_own(self):
        item = self.make_item("Drill", 4, category=self.counting)
        self.add(model=item.product_id, condition="+", condition_own="Scratched")
        self.add(model=item.product_id, condition="To be repaired")
        found = [(i.condition_label, self.quantity(i)) for i in Item.objects.all()]
        self.assertEqual({(label["name"], quantity, label["stops"]) for label, quantity in found},
                         {("Not marked", 4, False), ("Scratched", 1, False), ("To be repaired", 1, True)})

    def test_who_may_not_change_an_item_can_still_add_to_it(self):
        role = self.standard.role
        role.capabilities.remove(*role.capabilities.filter(code__in=["items.edit", "catalogue.manage"]))
        client = self.sign_in(self.standard, self.client_class())
        item = self.make_item("Drill", 4, category=self.counting)
        page = client.get(f"/items/new/?model={item.product_id}")
        for name in ("more-TOTAL_FORMS", "low_stock_at", "condition"):
            self.assertNotContains(page, f'name="{name}"')
        page = client.post("/items/new/", {
            "category": self.counting.pk, "name": "Saw", "stock-TOTAL_FORMS": 1, "stock-INITIAL_FORMS": 0,
            "stock-0-location": self.shelf.pk, "stock-0-quantity": 1, "more-TOTAL_FORMS": 1, "more-INITIAL_FORMS": 0,
            "more-0-label": "Never heard of", "more-0-value": "x"})
        self.assertContains(page, "add a new name")

    def test_batches_and_details_of_pieces(self):
        product = setups.create_product(CLI, category=self.counting, name="Acid", setup={"batches": True, "attributes": [
            {"label": "Purity", "level": "piece", "kind": "number"}]})
        page = self.add(model=product.pk, **{value_name("Purity"): "very"})
        self.assertTrue(page.context["form"][value_name("Purity")].errors)
        self.add(model=product.pk, batch="B7", expires="2020-01-31", **{value_name("Purity"): "99"})
        item = Item.objects.get()
        self.assertEqual((item.batch, str(item.expires), [v for _, v in item.extra_details()]), ("B7", "2020-01-31", ["99"]))
        page = self.client.get(f"/items/{item.pk}/")
        for text in ("B7", "31 January 2020, expired", "Purity"):
            self.assertContains(page, text)
        page = self.client.get(f"/items/{item.pk}/edit/")
        self.assertContains(page, 'value="2020-01-31"')
        data = {"model": product.pk, "version": item.version, "name": "Acid", "category": self.counting.pk,
                "stock-TOTAL_FORMS": 1, "stock-INITIAL_FORMS": 1, "stock-0-location": self.shelf.pk, "stock-0-quantity": 1}
        page = self.client.post(f"/items/{item.pk}/edit/", {**data, value_name("Purity"): "no"})
        self.assertTrue(page.context["form"][value_name("Purity")].errors)
        self.client.post(f"/items/{item.pk}/edit/", {**data, "batch": "B8", value_name("Purity"): "98"})
        item.refresh_from_db()
        self.assertEqual((item.batch, item.expires, list(item.extra.values())), ("B8", None, ["98"]))


class ItemPage(ModularPages):
    def mark(self, item, condition, **data):
        return self.client.post(f"/items/{item.pk}/condition/", {"condition": condition, **data}, follow=True)

    def test_some_of_a_counted_amount(self):
        self.filament(Green=5)
        item = Item.objects.get()
        page = self.client.get(f"/items/{item.pk}/")
        for text in ("PLA filament, Green", "Unused", "Did some change?", 'value="used"'):
            self.assertContains(page, text)
        self.assertNotContains(page, "Do not have")
        page = self.mark(item, "used", amount=2)
        self.assertContains(page, "2 marked “Used”")
        self.assertContains(page, "2 pcs <span dir=\"auto\">Used</span>")
        self.assertEqual(self.quantity(item), 3)
        for wrong in ({"amount": 99}, {"amount": "x"}, {"amount": 1, "condition": "nonsense"}):
            self.mark(item, **{"condition": "used", **wrong})
        self.assertEqual(self.quantity(item), 3)
        page = self.mark(item, "used", amount=3)  # nothing is left of this record, so show the other one
        self.assertRedirects(page, f"/items/{Item.objects.exclude(pk=item.pk).get().pk}/")

    def test_nothing_left(self):
        item = self.make_item(quantity=0)
        self.assertContains(self.client.get(f"/items/{item.pk}/"), "We don&#x27;t have this")
        self.filament(Green=1)
        item = Item.objects.get(variant__name="Green")
        services.adjust_stock(CLI, item, self.shelf, -1)
        self.assertContains(self.client.get(f"/items/{item.pk}/"), "Do not have")

    def test_only_a_label_shows_no_number(self):
        item = self.towels()
        page = self.client.get(f"/items/{item.pk}/")
        self.assertContains(page, "How is it now?")
        for text in ("big-count", "place-qty", "How many at", "Split into", "1 pcs"):
            self.assertNotContains(page, text)
        page = self.mark(item, "none")
        self.assertContains(page, 'state state-none" dir="auto">None')
        self.assertEqual(self.quantity(item), 0)
        self.client.post(f"/items/{item.pk}/stock/", {"direction": "add", "location": self.box.pk, "amount": 1})
        self.client.post(f"/items/{item.pk}/stock/", {"direction": "add", "location": self.shelf.pk, "amount": 1})
        self.client.post(f"/items/{item.pk}/move/", {"location": self.shelf.pk, "target": self.box.pk, "amount": 1})
        self.assertEqual((self.quantity(item), self.quantity(item, self.box)), (0, 1))
        self.assertEqual(self.client.get(f"/items/{item.pk}/take/").status_code, 302)

    def test_a_label_that_stops_taking(self):
        product = setups.create_product(CLI, template=Template.objects.get(name="Tool"), name="Hammer", category=self.counting)
        item = services.add_items(CLI, product, stock=[(self.shelf, 1)], condition="to-be-repaired")[0]
        page = self.client.get(f"/items/{item.pk}/")
        self.assertContains(page, "nobody can take it now")
        self.assertNotContains(page, f"/items/{item.pk}/take/")
        self.assertRedirects(self.client.get(f"/items/{item.pk}/take/"), f"/items/{item.pk}/")
        self.assertContains(self.client.get(f"/b/{self.shelf.pk}/take"), "be taken now")
        setups.change_setup(CLI, product, {**setups.setup_of(product), "comes_back": False})
        self.client.post(f"/items/{item.pk}/stock/", {"direction": "take", "location": self.shelf.pk, "amount": 1})
        self.assertEqual(self.quantity(item), 1)

    def test_who_may_change_it(self):
        item = self.towels()
        client = self.sign_in(self.viewer, self.client_class())
        self.assertNotContains(client.get(f"/items/{item.pk}/"), "How is it now?")
        self.assertEqual(client.post(f"/items/{item.pk}/condition/", {"condition": "none"}).status_code, 403)

    def test_choosing_the_version_later(self):
        item = self.make_item("PLA", 3, category=self.counting)
        setups.change_setup(CLI, item.product, {"attributes": [{"label": "Color", "kind": "colour", "level": "version"}]})
        self.assertContains(self.client.get(f"/items/{item.pk}/"), "what the color is")
        data = {"model": item.product_id, "version": item.version, "name": "PLA", "category": self.counting.pk,
                "stock-TOTAL_FORMS": 1, "stock-INITIAL_FORMS": 1, "stock-0-location": self.shelf.pk, "stock-0-quantity": 4}
        self.client.post(f"/items/{item.pk}/edit/", {**data, value_name("Color"): "Blue"})
        item = Item.objects.get()
        self.assertEqual((str(item), self.quantity(item)), ("PLA, Blue", 4))

    def test_editing_something_with_only_a_label(self):
        item = self.towels(self.shelf, self.box)
        services.label_at(CLI, self.box, item, "none")
        page = self.client.get(f"/items/{item.pk}/edit/")
        self.assertNotContains(page, "stock-0-quantity")
        self.client.post(f"/items/{item.pk}/edit/", {
            "model": item.product_id, "version": item.version + 1, "name": "Towels", "category": self.counting.pk,
            "stock-TOTAL_FORMS": 2, "stock-INITIAL_FORMS": 2, "stock-0-location": self.shelf.pk,
            "stock-1-location": self.box.pk})
        item = Item.objects.get()
        self.assertEqual((item.name, self.quantity(item), self.quantity(item, self.box)), ("Towels", 1, 0))


class ModelPage(ModularPages):
    def test_versions_with_their_own_count(self):
        product = self.filament(Green=5, Red=1, Blue=0)
        services.adjust_stock(CLI, Item.objects.get(variant__name="Red"), self.shelf, -1)
        page = self.client.get(f"/models/{product.pk}/")
        for text in ("Green", "5 pcs", "Do not have", "None added yet", "Material",
                     f"/models/{product.pk}/versions/new/", f"model={product.pk}&amp;version="):
            self.assertContains(page, text)
        self.assertEqual({p["version"].name: p["total"] for p in page.context["sections"]}, {"Green": 5, "Red": 0, "Blue": 0})
        services.adjust_stock(CLI, Item.objects.get(variant__name="Green"), self.shelf, -4)
        self.assertContains(self.client.get(f"/models/{product.pk}/"), "Low, warns at 1")

    def test_queries_do_not_grow_with_the_versions(self):
        product = self.filament(Green=1, Red=1)
        self.client.get(f"/models/{product.pk}/")
        first = self._queries(product)
        key = product.own_attributes("version")[0].key
        for n in range(6):
            variant = setups.version_for(CLI, product, {key: f"Shade {n}"})
            services.add_items(CLI, product, stock=[(self.shelf, 1)], variant=variant)
        self.assertEqual(self._queries(product), first)

    def _queries(self, product):
        with CaptureQueriesContext(connection) as caught:
            self.client.get(f"/models/{product.pk}/")
        return len(caught)

    def test_add_change_and_delete_a_version(self):
        product = self.filament(Green=1)
        address, color = f"/models/{product.pk}/versions/", value_name("Color")
        self.assertContains(self.client.post(f"{address}new/", {color: ""}), "Say the color.")
        self.client.post(f"{address}new/", {color: "Red", "low_stock_at": 4, "alert": ""})
        red = Variant.objects.get(name="Red")
        self.assertEqual((red.low_stock_at, red.alert_on), (4, None))
        self.assertContains(self.client.post(f"{address}{red.pk}/", {color: "Green"}), "with these details already")
        self.client.post(f"{address}{red.pk}/", {color: "Dark red", "alert": "off"})
        red.refresh_from_db()
        self.assertEqual((red.name, red.low_stock_at, red.alert_on), ("Dark red", None, False))
        green = Variant.objects.get(name="Green")
        self.client.post(f"{address}{green.pk}/delete/")
        self.client.post(f"{address}{red.pk}/delete/")
        self.assertEqual(list(product.variants.all()), [green])
        self.client.post(f"{address}{green.pk}/", {color: "Lime"})
        self.assertEqual(Item.objects.get().extra_text, "Lime")
        plain = services.create_product(CLI, name="Plain", category=self.counting)
        self.assertRedirects(self.client.get(f"/models/{plain.pk}/versions/new/"), f"/models/{plain.pk}/")
        self.assertEqual(self.client.get(f"/models/{plain.pk}/versions/{green.pk}/").status_code, 404)

    def test_the_alert_of_a_version_can_be_locked(self):
        self.template = setups.save_template(CLI, self.template, setup={**self.template.setup, "locks": ["alert"]})
        product = self.filament(Green=1)
        green = Variant.objects.get()
        page = self.client.get(f"/models/{product.pk}/versions/{green.pk}/")
        self.assertNotContains(page, 'name="low_stock_at"')
        self.client.post(f"/models/{product.pk}/versions/{green.pk}/", {value_name("Color"): "Lime", "low_stock_at": 8})
        green.refresh_from_db()
        self.assertEqual((green.name, green.low_stock_at), ("Lime", None))


class Combining(ModularPages):
    def setUp(self):
        super().setUp()
        self.models = [services.create_product(CLI, name=f"PLA {c}", category=self.counting) for c in ("Green", "Red", "Blue")]
        self.items = [services.add_items(CLI, p, stock=[(self.shelf, n)])[0] for n, p in enumerate(self.models, 1)]
        self.page = f"/models/{self.models[0].pk}/combine/"

    def combine(self, *others, **data):
        return self.client.post(self.page, {
            "name": "PLA", "label": "color", "with": [p.pk for p in others],
            **{f"value_{p.pk}": p.name[4:] for p in self.models}, **data})

    def test_similar_ones_are_suggested(self):
        services.create_product(CLI, name="Tape", category=self.counting)
        pieces = self.make_pieces(1)[0].product
        page = self.client.get(self.page)
        self.assertEqual([(r["product"].name, r["value"]) for r in page.context["rows"]],
                         [("PLA Green", "Green"), ("PLA Blue", "Blue"), ("PLA Red", "Red")])
        self.assertContains(page, 'name="name" value="PLA"')
        self.assertContains(page, "Show 1 more")
        self.assertContains(self.client.get(f"{self.page}?all=1"), "Tape")
        self.assertNotContains(self.client.get(f"{self.page}?all=1"), pieces.name)

    def test_a_comma_in_the_names_is_left_out(self):
        small, large = (services.create_product(CLI, name=name, category=self.counting)
                        for name in ("Gripper finger, small", "Gripper finger large"))
        page = self.client.get(f"/models/{small.pk}/combine/")
        self.assertEqual([(r["product"], r["value"]) for r in page.context["rows"]], [(small, "small"), (large, "large")])
        self.assertContains(page, 'name="name" value="Gripper finger"')

    def test_combining(self):
        self.assertRedirects(self.combine(self.models[1]), f"/models/{self.models[0].pk}/")
        self.assertEqual({str(i): self.quantity(i) for i in Item.objects.all()},
                         {"PLA, Green": 1, "PLA, Red": 2, "PLA Blue": 3})
        self.assertEqual({i.pk for i in Item.objects.filter(extra_text="Red")}, {self.items[1].pk})

    def test_what_can_go_wrong_changes_nothing(self):
        for data in ({"label": ""}, {"name": ""}, {"name": "x"}, {f"value_{self.models[1].pk}": "green"}, {"with": []},
                     {"name": "PLA Blue"}):
            with self.subTest(data):
                self.assertContains(self.combine(self.models[1], **data), "notice-error")
                self.assertEqual((Product.objects.count(), Variant.objects.count()), (3, 0))

    def test_both_permissions_are_needed(self):
        for extra in ("items.edit", "items.delete"):
            client = self.sign_in(self.make_user(extra[6:], "view-only", extra=[extra]), self.client_class())
            self.assertEqual(client.get(self.page).status_code, 403)
        both = self.make_user("both", "view-only", extra=["items.edit", "items.delete"])
        client = self.sign_in(both, self.client_class())
        page = client.post(self.page, {"name": "PLA", "label": "Shade", "with": [self.models[1].pk],
                                       **{f"value_{p.pk}": p.name for p in self.models}})
        self.assertContains(page, "known yet")
        self.assertFalse(Attribute.objects.filter(label="Shade").exists())

    def test_conditions_follow(self):
        labels = {"conditions": [{"name": "New"}, {"name": "Old"}]}
        for product in self.models[:2]:
            setups.change_setup(CLI, product, labels)
        services.set_condition(CLI, self.items[1], "old")
        setups.change_setup(CLI, self.models[0], {"conditions": [{"name": "Fresh"}, {"id": "aged", "name": "old"}]})
        self.combine(self.models[1])
        self.assertEqual(Item.objects.get(pk=self.items[1].pk).condition, "aged")


class Scanning(ModularPages):
    def label(self, item, key, place=None, client=None):
        place = place or self.shelf
        return (client or self.client).post(f"/b/{place.pk}/do/label", {"item": item.pk, "condition": key, "from": "take"})

    def test_one_tap_instead_of_numbers(self):
        item = self.towels()
        page = self.client.get(f"/b/{self.shelf.pk}/take")
        self.assertContains(page, "Running low")
        self.assertNotContains(page, 'name="amount"')
        self.assertRedirects(self.label(item, "running-low"), f"/b/{self.shelf.pk}/take")
        item.refresh_from_db()
        self.assertEqual(item.condition, "running-low")
        self.label(item, "nonsense")
        self.label(item, "none")
        item.refresh_from_db()
        self.assertEqual((item.condition, self.quantity(item)), ("none", 0))
        self.label(item, "exists", self.box)  # found in another place
        self.assertEqual((self.quantity(item), self.quantity(item, self.box)), (0, 1))
        viewer = self.sign_in(self.viewer, self.client_class())
        self.assertEqual(self.label(item, "none", self.box, viewer).status_code, 403)
        self.assertEqual(self.quantity(item, self.box), 1)

    def test_none_is_only_about_this_place(self):
        item = self.towels(self.shelf, self.box)
        self.label(item, "none")
        item.refresh_from_db()
        self.assertEqual((item.condition, self.quantity(item), self.quantity(item, self.box)), ("exists", 0, 1))

    def test_a_counted_thing_has_no_such_buttons(self):
        self.filament(Green=2)
        item = Item.objects.get()
        self.label(item, "used")
        item.refresh_from_db()
        self.assertEqual(item.condition, "unused")

    def test_checking_asks_if_it_is_still_here(self):
        item = self.towels()
        self.filament(Green=2)
        green = Item.objects.get(variant__name="Green")
        page = self.client.get(f"/b/{self.shelf.pk}/check")
        self.assertContains(page, "Still here")
        self.assertContains(page, "PLA filament, Green")
        data = {f"was_{item.pk}": 1, f"was_{green.pk}": 2, f"count_{green.pk}": 2}
        self.client.post(f"/b/{self.shelf.pk}/do/check", {**data, f"count_{item.pk}": ["0", "1"]})
        self.assertEqual(self.quantity(item), 1)
        self.client.post(f"/b/{self.shelf.pk}/do/check", {**data, f"count_{item.pk}": "0"})
        item.refresh_from_db()
        self.assertEqual((self.quantity(item), item.condition), (0, "none"))

    def test_new_versions_go_through_the_form(self):
        product = self.filament(Green=1)
        self.assertContains(self.client.get(f"/b/{self.shelf.pk}/put?q=PLA"), f"/items/new/?model={product.pk}")

    def test_without_an_account(self):
        """Versions belong to the name. Condition labels are nobody else's business."""
        item = self.towels()
        services.set_condition(CLI, item, "running-low")
        self.filament(Green=2)
        green = Item.objects.get(variant__name="Green")
        services.set_condition(CLI, green, "used", 1, self.shelf)
        public = self.client_class()
        page = public.get(f"/b/{self.shelf.pk}-{self.shelf.code}")
        self.assertContains(page, "PLA filament, Green</span><strong class=\"place-qty\">2</strong>")
        self.assertContains(page, "Paper towels")
        for text in ("Running low", "Used", "Unused", ">1<", "Material"):
            self.assertNotContains(page, text)
        page = public.get(f"/i/{item.pk}-{item.code}")
        self.assertContains(page, "Available")
        for text in ("Running low", "1 pcs"):
            self.assertNotContains(page, text)
        page = public.get(f"/i/{green.pk}-{green.code}")
        self.assertContains(page, "PLA filament, Green")
        self.assertNotContains(page, "Unused")

    def test_loans_still_work_for_counted_things_that_come_back(self):
        product = setups.create_product(CLI, template=Template.objects.get(name="Tool"), name="Hammer", category=self.counting)
        item = services.add_items(CLI, product, stock=[(self.shelf, 3)])[0]
        self.client.post(f"/b/{self.shelf.pk}/do/take", {"pick": item.pk, f"amount_{item.pk}": 2, "who": "me", "why": "Repair"})
        self.assertEqual(Loan.objects.open().get().quantity, 2)
