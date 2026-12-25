"""Adding, seeing and using things that have versions, condition labels, batches, or only a label."""
from django.core.exceptions import ValidationError
from django.db import connection
from django.test.utils import CaptureQueriesContext

from inventory import services, setups
from inventory.forms import value_name
from inventory.models import Attribute, Item, Loan, Product, Template, Variant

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
    def test_the_templates_to_start_from(self):
        setups.save_template(CLI, name="Own one", category=self.counting, setup={})
        old = setups.save_template(CLI, name="Old one", setup={})
        setups.set_template_archived(CLI, old, True)
        page = self.client.get(f"/items/new/?category={self.counting.pk}")
        self.assertNotContains(page, "Old one")
        text = page.content.decode()
        self.assertLess(text.index("Own one</option>"), text.index("Filament</option>"))

    def test_choosing_a_template_without_javascript(self):
        setups.save_template(CLI, self.template, details={"manufacturer": "Acme"})
        page = self.add(fill="template", template=self.template.pk, name="PETG", notes="Typed before",
                        **{"stock-0-quantity": 7})
        for text in ("Material", "Color", "Almost empty", 'value="Acme"', 'value="PETG"', "Typed before", 'value="7"',
                     "a version is at or below", "From the template"):
            self.assertContains(page, text)
        self.assertNotContains(page, "field-error")
        self.assertFalse(Product.objects.exists())
        # Another template takes the brand of this one away again, but not what was typed.
        page = self.add(fill="template", template="", filled_from=self.template.pk, manufacturer="Acme", low_stock_at=1)
        self.assertNotContains(page, 'value="Acme"')
        self.assertIsNone(page.context["form"]["low_stock_at"].value() or None)
        page = self.add(fill="template", template="", filled_from=self.template.pk, manufacturer="Other")
        self.assertContains(page, 'value="Other"')

    def test_saving_with_a_template_whose_questions_were_not_seen(self):
        self.assertContains(self.add(template=self.template.pk), "Nothing is added yet")
        self.assertFalse(Product.objects.exists())

    def test_a_template_from_a_link(self):
        page = self.client.get(f"/items/new/?template={self.template.pk}")
        self.assertContains(page, f'<option value="{self.template.pk}" selected>')
        self.assertContains(page, value_name("Material"))
        self.assertEqual(self.client.get("/items/new/?template=x&model=99999999&version=é").status_code, 200)

    def from_template(self, **data):
        return self.add(**{"template": self.template.pk, "filled_from": self.template.pk, "low_stock_at": 1,
                           "condition": "unused", value_name("Material"): "PETG", value_name("Color"): "green", **data})

    def test_a_new_model_with_a_version(self):
        response = self.from_template(condition="used", **{"stock-0-quantity": 3})
        item = Item.objects.get()
        self.assertRedirects(response, f"/items/{item.pk}/")
        self.assertEqual((str(item), item.condition, self.quantity(item), item.product.attribute_text, item.product.template),
                         ("PETG, Green", "used", 3, "PETG", self.template))
        self.assertFalse(Template.objects.filter(name="PETG").exists())  # the same one exists

    def test_what_is_missing_is_said_at_the_field(self):
        for data, name in ({value_name("Material"): ""}, "Material"), ({value_name("Color"): ""}, "Color"):
            with self.subTest(name):
                page = self.from_template(**data)
                self.assertTrue(page.context["form"][value_name(name)].errors)
                self.assertFalse(Product.objects.exists())

    def test_a_changed_number_is_saved_as_a_template_unless_told_otherwise(self):
        self.from_template(low_stock_at=5)
        self.assertEqual(Product.objects.get(name="PETG").low_stock_at, 5)
        self.assertEqual(Template.objects.get(name="PETG").setup["alert"], {"on": True, "at": 5, "scope": "version"})
        self.from_template(low_stock_at=6, name="ABS", no_template="on")
        self.assertFalse(Template.objects.filter(name="ABS").exists())

    def test_settings_of_its_own(self):
        """“More settings” in the add form, without JavaScript."""
        page = self.client.get("/items/new/")
        self.assertContains(page, "More settings")
        editor = {"setup-shown": "1", "setup-tracking": "counted", "setup-alert_on": "on", "setup-alert_scope": "total",
                  "filled_from": ""}
        page = self.add(name="Ladder", **editor, **{"setup-do": "attributes:add", "stock-0-quantity": 2})
        self.assertContains(page, 'name="setup-attributes-0-label"')
        self.assertContains(page, 'value="Ladder"')
        self.assertNotContains(page, "field-error")
        editor |= {"setup-attributes": "0", "setup-attributes-0-label": "Height", "setup-attributes-0-kind": "number",
                   "setup-attributes-0-level": "item", "low_stock_at": 1}
        page = self.add(name="Ladder", **editor, **{"stock-0-quantity": 2})
        self.assertContains(page, "Nothing is added yet")
        self.assertContains(page, value_name("Height"))
        self.assertFalse(Product.objects.exists())
        self.add(name="Ladder", **editor, **{"stock-0-quantity": 2, value_name("Height"): "3"})
        product = Product.objects.get()
        self.assertEqual((product.attribute_text, product.low_stock_at, product.tracking), ("3", 1, "counted"))
        self.assertEqual(Item.objects.get().stock.get().quantity, 2)
        self.assertEqual(Template.objects.get(name="Ladder").setup["attributes"][0]["label"], "Height")

    def test_a_mistake_in_the_settings_adds_nothing(self):
        page = self.add(name="Ladder", **{"setup-shown": "1", "setup-alert_on": "on", "setup-alert_scope": "place",
                                          "low_stock_at": 2, "filled_from": ""})
        self.assertContains(page, "Choose the place that the alert is about.")
        self.assertFalse(Product.objects.exists())

    def test_only_a_number_to_warn_at_makes_no_template(self):
        self.add(name="Ladder", low_stock_at=2)
        self.assertEqual(Product.objects.get().low_stock_at, 2)
        self.assertFalse(Template.objects.filter(name="Ladder").exists())

    def test_a_category_with_templates_is_not_deleted(self):
        setups.save_template(CLI, name="Own one", category=self.counting, setup={})
        with self.assertRaisesMessage(ValidationError, "used by templates"):
            services.delete_entry(CLI, self.counting)

    def test_a_locked_number_stays(self):
        self.template = setups.save_template(CLI, self.template, setup={**self.template.setup, "locks": ["alert"]})
        self.assertContains(self.client.get(f"/items/new/?template={self.template.pk}"), "The template decides this.")
        self.from_template(low_stock_at=9)
        self.assertEqual(Product.objects.get().low_stock_at, 1)

    def test_more_of_an_existing_model(self):
        product = self.filament(Green=2)
        page = self.client.get(f"/items/new/?model={product.pk}&version={Variant.objects.get().pk}")
        self.assertContains(page, f'<option value="{Variant.objects.get().pk}" selected>Green</option>')
        self.assertNotContains(page, 'value="PLA"')
        self.assertContains(self.add(model=product.pk), "Choose which version this is.")
        self.add(model=product.pk, variant=Variant.objects.get().pk, condition="unused")
        self.assertEqual(self.quantity(Item.objects.get()), 3)
        self.add(model=product.pk, variant="new", **{value_name("Color"): "Red"})
        self.assertEqual(sorted(str(i) for i in Item.objects.all()), ["PLA filament, Green", "PLA filament, Red"])
        other = setups.create_product(CLI, template=self.template, name="Other", category=self.counting,
                                      values={"Material": "x"})
        self.add(model=other.pk, variant=Variant.objects.first().pk)
        self.assertFalse(other.items.exists())

    def test_only_a_label(self):
        template = Template.objects.get(name="Consumable")
        page = self.client.get(f"/items/new/?template={template.pk}")
        for name in ("stock-0-quantity", "low_stock_at", "unit"):
            self.assertNotContains(page, f'name="{name}"')
        self.assertContains(page, "Running low")
        data = {"template": template.pk, "filled_from": template.pk, "stock-0-quantity": ""}
        for name, condition, quantity in ("Soap", "running-low", 1), ("Bags", "none", 0):
            self.add(name=name, condition=condition, **data)
            item = Item.objects.get(product__name=name)
            self.assertEqual((item.condition, self.quantity(item)), (condition, quantity))
            self.assertEqual(item.product.unit, "pcs")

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
        self.assertContains(self.client.get(f"/items/{item.pk}/"), "which version it is")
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
        for text in ("Green", "5 pcs", "Do not have", "None added yet", "Material", "Made from the template",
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
        self.assertContains(self.client.post(f"{address}new/", {color: ""}), "Choose or type: Color.")
        self.client.post(f"{address}new/", {color: "Red", "low_stock_at": 4, "alert": ""})
        red = Variant.objects.get(name="Red")
        self.assertEqual((red.low_stock_at, red.alert_on), (4, None))
        self.assertContains(self.client.post(f"{address}{red.pk}/", {color: "Green"}), "exists already")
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
