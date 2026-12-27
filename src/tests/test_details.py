"""Details that people add along the way: as many as they like, always asked or not, and never mixed up."""
import hashlib
import json
import zipfile

from django.core.exceptions import ValidationError

from accounts.models import Capability
from audit.models import AuditEvent
from core import archives
from inventory import csv_io, packs, services, setups
from inventory.alerts import find_alerts
from inventory.always_asked import ask_always
from inventory.forms import value_name
from inventory.models import Attribute, Category, Item, Location, Product, ProductAttribute, Template, Variant
from inventory.own_choices import give_own_choices

from .helpers import CLI, AppTestCase


def detail(label, value="", old="", always=True):
    return {"label": label, "value": value, "old": old, "always": always}


class Details(AppTestCase):
    def setUp(self):
        self.cables = self.counted()
        self.sign_in(self.standard)

    def cable(self, quantity=5, **setup):
        product = setups.create_product(CLI, name="USB A cable", category=self.cables, setup=setup)
        if quantity:
            services.add_items(CLI, product, stock=[(self.shelf, quantity)])
        return product

    def add(self, *details, product=None, follow=False, **data):
        rows = {"more-TOTAL_FORMS": len(details), "more-INITIAL_FORMS": 0}
        for n, one in enumerate(details):
            rows |= {f"more-{n}-{name}": value for name, value in one.items() if value}
        what = {"model": product.pk} if product else {"category": self.cables.pk, "name": "USB A cable"}
        return self.client.post("/items/new/", {
            **what, "stock-TOTAL_FORMS": 1, "stock-INITIAL_FORMS": 0, "stock-0-location": self.shelf.pk,
            "stock-0-quantity": 3, **rows, **data}, follow=follow)

    def amounts(self):
        return {str(item): item.stock.get().quantity for item in Item.objects.all()}

    def test_a_detail_is_asked_from_then_on(self):
        product = self.cable()
        self.add(detail("Length", "2m", old="1m"), product=product)
        self.assertEqual(self.amounts(), {"USB A cable, 1m": 5, "USB A cable, 2m": 3})
        page = self.client.get(f"/items/new/?model={product.pk}")
        for value in ("1m", "2m", "+"):
            self.assertContains(page, f'name="{value_name("Length")}" value="{value}"')
        self.assertContains(self.add(product=product), "Say the length.")
        page = self.add(product=product, follow=True, **{value_name("Length"): "2m"})
        self.assertContains(page, "Added 3 × USB A cable, 2m. You now have 11.")
        self.assertEqual(self.amounts(), {"USB A cable, 1m": 5, "USB A cable, 2m": 6})

    def test_what_is_there_may_stay_unknown(self):
        product = self.cable()
        self.add(detail("Length", "2m"), product=product)
        self.assertEqual(self.amounts(), {"USB A cable": 5, "USB A cable, 2m": 3})
        self.assertContains(self.client.get("/items/"), "not known")
        self.assertContains(self.client.get(f"/items/{product.items.get(variant=None).pk}/"), "what the length is")

    def test_any_number_and_not_all_are_asked(self):
        labels = ["Length", "Color", "Connector", "Shielding", "Speed", "Sleeve", "Jacket"]
        self.add(*[detail(label, f"{label} 1", always=n < 2) for n, label in enumerate(labels)])
        product = Product.objects.get()
        self.assertEqual([own.required for own in product.own_attributes("version")], [True, True] + [False] * 5)
        self.add(product=product, **{value_name("Length"): "2m", value_name("Color"): "Red"})
        self.assertEqual(Variant.objects.get(name="2m, Red").values.keys(),
                         {own.key for own in product.own_attributes("version")[:2]})
        page = self.client.get("/items/")
        self.assertEqual(len(page.context["page"].object_list[0].lines), 2)

    def test_the_same_name_with_another_detail_is_not_mixed_up(self):
        """Something that was “the same for all” until now becomes what makes them different."""
        product = setups.create_product(CLI, name="Patch lead", category=self.cables, setup={
            "attributes": [{"label": "Reach", "kind": "text", "level": "item"}]}, values={"Reach": "2m"})
        services.add_items(CLI, product, stock=[(self.shelf, 3)])
        self.assertContains(self.client.get("/items/"), "Reach 2m")
        self.add(detail("Reach", "12m"), product=product)
        self.assertEqual(self.amounts(), {"Patch lead, 2m": 3, "Patch lead, 12m": 3})

    def test_a_template_with_a_name_that_is_there_already(self):
        """12m was once counted with the 2m of the same name, and nobody could see it any more."""
        setup = {"attributes": [{"label": "Reach", "kind": "text", "level": "item"}]}
        product = setups.create_product(CLI, name="Patch lead", category=self.cables, setup=setup, values={"Reach": "2m"})
        services.add_items(CLI, product, stock=[(self.shelf, 3)])
        template = setups.save_template(CLI, name="Lead", setup=setup)
        what = {"template": template.pk, "name": "patch lead", value_name("Reach"): "12m"}
        page = self.add(**what, **{"stock-0-quantity": ""})  # another mistake doesn't lose it either
        self.assertContains(page, "Say how many.")
        self.assertContains(page, 'value="12m"')
        self.assertContains(self.add(**what, serials="A1"), "without serial numbers")
        self.assertContains(self.add(**what, batch="7"), "without batches")
        self.assertEqual(self.amounts(), {"Patch lead": 3})
        self.add(**what)
        self.assertEqual(self.amounts(), {"Patch lead, 2m": 3, "Patch lead, 12m": 3})
        self.add(**what)
        self.add(**{**what, value_name("Reach"): "+", "o" + value_name("Reach")[1:]: "2M"})
        self.assertEqual(self.amounts(), {"Patch lead, 2m": 6, "Patch lead, 12m": 6})

    def test_a_template_when_the_account_may_only_add(self):
        setup = {"attributes": [{"label": "Reach", "kind": "text", "level": "item"}]}
        product = setups.create_product(CLI, name="Patch lead", category=self.cables, setup=setup, values={"Reach": "2m"})
        services.add_items(CLI, product, stock=[(self.shelf, 3)])
        template = setups.save_template(CLI, name="Lead", setup=setup)
        self.standard.role.capabilities.remove(*Capability.objects.filter(code="items.edit"))
        what = {"template": template.pk, "name": "Patch lead"}
        self.assertContains(self.add(**what, **{value_name("Reach"): "12m"}), "its reach isn&#x27;t 12m")
        self.add(**what, **{value_name("Reach"): "2m"})
        self.assertEqual(self.amounts(), {"Patch lead": 6})

    def test_a_length_of_12m_when_length_was_a_number(self):
        Attribute.objects.create(label="Length", kind="number")
        self.add(detail("length", "12"))
        self.assertEqual(Attribute.objects.get(label="Length").kind, "number")
        self.add(detail("Length", "12m"), name="HDMI cable")
        self.assertEqual(Attribute.objects.get(label="Length").kind, "text")
        self.assertEqual(self.amounts(), {"USB A cable, 12": 3, "HDMI cable, 12m": 3})
        Attribute.objects.create(label="Bought", kind="date")
        self.assertContains(self.add(detail("Bought", "last year"), name="DVI cable"), "must be a date")

    def test_somebody_can_choose_text_in_the_settings(self):
        Attribute.objects.create(label="Length", kind="number")
        product = self.cable()
        rows = [{"label": "Length", "kind": "text", "level": "item"}]
        setups.change_setup(CLI, product, {"attributes": rows}, values={"Length": "12m"})
        self.assertEqual(Attribute.objects.get(label="Length").kind, "text")
        with self.assertRaisesMessage(ValidationError, "exists already, as “Text”"):
            setups.change_setup(CLI, product, {"attributes": [{**rows[0], "kind": "number"}]})

    def test_mistakes_in_a_detail(self):
        product = self.cable()
        self.add(detail("Length", "2m"), product=product)
        for row, words in ((detail("", "2m"), "Say which detail this is"), (detail("Color"), "Say the color."),
                           (detail("LENGTH", "3m"), "“Length” is there already.")):
            page = self.add(row, product=product, **{value_name("Length"): "2m"})
            self.assertContains(page, words)
        self.add(detail(""), product=product, **{value_name("Length"): "2m"})  # an empty row is nothing
        self.assertEqual(self.amounts(), {"USB A cable": 5, "USB A cable, 2m": 6})

    def test_another_row_without_javascript(self):
        page = self.add(detail("Length", "2m"), detail="1", **{"stock-0-quantity": ""})
        self.assertContains(page, 'value="2m"')
        self.assertContains(page, 'name="more-1-label"')
        self.assertNotContains(page, "field-error")
        self.assertFalse(Product.objects.exists())

    def test_values_that_look_the_same(self):
        product = self.cable(0, attributes=[{"label": label, "level": "version", "required": False} for label in ("A", "B")])
        a, b = (own.key for own in product.own_attributes("version"))
        made = [setups.version_for(CLI, product, given) for given in (
            {a: "10"}, {b: "10"}, {a: "10", b: "10"}, {b: "10", a: ""})]
        self.assertEqual([v.name for v in made], ["10", "B: 10", "10, 10", "B: 10"])
        self.assertIsNone(setups.version_for(CLI, product, {}))

    def test_a_detail_that_is_filled_in_is_not_lost(self):
        product = self.cable()
        self.add(detail("Length", "2m"), product=product)
        with self.assertRaisesMessage(ValidationError, "filled in already"):
            setups.change_setup(CLI, product, {"attributes": []})

    def test_low_is_about_each_kind(self):
        product = self.cable()
        self.add(detail("Length", "2m", old="1m"), product=product, low_stock_at=3)
        self.assertEqual([str(alert) for alert in find_alerts()], ["USB A cable, 2m"])

    def test_required_serial_numbers_are_asked(self):
        category = Category.objects.get(name="Switches")
        services.save_entry(CLI, Category, category, serial_numbers="required")
        what = {"category": category.pk, "name": "Catalyst", "stock-0-quantity": 2}
        page = self.client.get(f"/items/new/?category={category.pk}&name=Catalyst&start=1").content.decode()
        self.assertLess(page.index('name="serials"'), page.index("More options"))
        self.assertContains(self.add(**what), "always needs the serial numbers")
        self.assertContains(self.add(**what, serials="A1"), "Enter one for each")
        self.assertFalse(Item.objects.exists())
        self.add(**what, serials="A1\nA2")
        self.assertEqual(sorted(Item.objects.values_list("serial_number", flat=True)), ["A1", "A2"])
        page = self.client.get(f"/items/new/?category={self.cables.pk}&name=Rope&start=1")
        self.assertNotContains(page, 'name="serials"')

    def test_who_owns_it(self):
        product = self.cable()
        self.add(product=product, owned="me")
        self.add(product=product, owned="other", owner_person="Robin")
        self.assertEqual(sorted(Item.objects.values_list("owner_name", flat=True)),
                         sorted(["", "Robin", self.standard.display_name]))
        self.assertEqual(Product.objects.with_totals().get().total, 5)

    # --- Changing it all on one page ---

    def change(self, product, **data):
        page = self.client.get(f"/models/{product.pk}/edit/")
        given = {"name": product.name, "category": product.category_id, "unit": "pcs", "version": product.version, "d-shown": 1,
                 "more-TOTAL_FORMS": 0, "more-INITIAL_FORMS": 0}
        for form in [page.context["asked"], *page.context["lines"]]:
            for name in form.fields:
                if (value := form[name].value()) not in (None, False, ""):
                    given[form.add_prefix(name)] = "on" if value is True else value
        return self.client.post(f"/models/{product.pk}/edit/", {k: v for k, v in {**given, **data}.items() if v is not None})

    def test_the_edit_page(self):
        product = self.cable()
        self.add(detail("Length", "2m", old="1m"), product=product)
        product.refresh_from_db()
        length = product.own_attributes("version")[0].key
        one, two = Item.objects.order_by("pk")
        stock = one.stock.get()
        response = self.change(product, **{f"i{one.pk}-{length}": "150cm", f"i{one.pk}-amount{stock.pk}": 9,
                                           f"i{one.pk}-place{stock.pk}": self.box.pk, "low_stock_at": 1, "name": "USB cable"})
        self.assertRedirects(response, f"/models/{product.pk}/")
        self.assertEqual(self.amounts(), {"USB cable, 150cm": 9, "USB cable, 2m": 3})
        self.assertEqual(one.stock.get().location, self.box)
        self.assertEqual(sorted(product.variants.values_list("name", flat=True)), ["150cm", "2m"])  # “1m” is gone
        product.refresh_from_db()
        # The two become the same, and both records keep the number on their label.
        self.change(product, **{f"i{one.pk}-{length}": "2M", f"d-{length}": None})
        self.assertEqual(product.variants.get().items.count(), 2)
        self.assertFalse(ProductAttribute.objects.get().required)
        product.refresh_from_db()
        response = self.change(product, **{"more-TOTAL_FORMS": 1, "more-0-label": "Color", "more-0-always": "on"})
        self.assertRedirects(response, f"/models/{product.pk}/edit/")
        self.assertContains(self.client.get(f"/models/{product.pk}/edit/"), "Color")
        product.refresh_from_db()
        self.assertContains(self.change(product, **{f"i{two.pk}-amount{two.stock.get().pk}": ""}), "Say how many.")
        self.assertContains(self.change(product, version=1), "Someone else changed")
        late = {f"i{two.pk}-version": 99, f"i{two.pk}-{length}": "3m"}
        self.assertContains(self.change(product, **late), "Someone else changed")

    def test_the_edit_page_with_only_a_label_and_with_pieces(self):
        towels = setups.create_product(CLI, setup={"tracking": "label"}, name="Towels", category=self.cables)
        item, = services.add_items(CLI, towels, stock=[(self.shelf, 1)])
        self.change(towels, **{f"i{item.pk}-place{item.stock.get().pk}": self.box.pk})
        self.assertEqual((item.stock.get().location, item.stock.get().quantity), (self.box, 1))
        pieces = self.make_pieces(2)
        self.change(pieces[0].product, **{f"i{pieces[0].pk}-place{pieces[0].stock.get().pk}": self.box.pk})
        self.assertEqual([p.stock.get().location for p in pieces], [self.box, self.shelf])

    # --- What came before, and other ways in ---

    def test_versions_from_before_stay_required(self):
        product = self.cable(0, attributes=[{"label": "Length", "level": "version"}])
        ProductAttribute.objects.update(required=False)
        template = setups.save_template(CLI, name="T", setup={"attributes": [{"label": "Length", "level": "version"}]})
        template.setup["attributes"][0]["required"] = False
        template.save()
        ask_always(ProductAttribute, Template)
        template.refresh_from_db()
        self.assertTrue(product.own_attributes("version")[0].required and template.setup["attributes"][0]["required"])

    def test_csv_with_a_detail_that_is_left_out(self):
        product = self.cable(0, attributes=[{"label": "Length", "level": "version"},
                                            {"label": "Color", "level": "version", "required": False}])
        variant = csv_io.find_version(CLI, product, "Length: 2m")
        self.assertEqual((variant.name, csv_io.describe_version(product, variant)), ("2m", "Length: 2m"))
        self.assertEqual(csv_io.find_version(CLI, product, "Length: 2M"), variant)
        with self.assertRaisesMessage(ValidationError, "Write it as"):
            csv_io.find_version(CLI, product, "Color: Red")

    def test_a_pack_with_a_detail_that_is_left_out(self):
        product = self.cable(0, attributes=[{"label": "Length", "level": "version"},
                                            {"label": "Color", "level": "version", "required": False}])
        length, color = (own.key for own in product.own_attributes("version"))
        for given in ({length: "2m"}, {length: "2m", color: "Red"}):
            setups.version_for(CLI, product, given)
        content = packs.read_json(packs.make(CLI, "Cables", models=True)[1])
        back = content["models"][0]
        self.assertEqual([own["required"] for own in back["settings"]["attributes"]], [True, False])
        self.assertEqual([version["values"] for version in back["versions"]],
                         [{"Length": "2m"}, {"Length": "2m", "Color": "Red"}])

    def test_a_room_and_a_detail_called_items(self):
        room = services.save_entry(CLI, Location, room="items", kind="place")
        product = self.cable(0, attributes=[{"label": "items", "level": "version"}])
        version = setups.version_for(CLI, product, {product.own_attributes("version")[0].key: "2m"})
        services.add_items(CLI, product, variant=version, stock=[(room, 1)])
        page = self.client.get("/items/")
        self.assertContains(page, 'optgroup label="items"', count=2)
        self.assertContains(page, "items: 2m")


class StartFromTemplate(AppTestCase):
    def setUp(self):
        self.sign_in(self.standard)
        self.filament = Template.objects.get(name="Filament")
        self.cables = self.counted()

    def test_templates_for_every_category_can_be_seen(self):
        page = self.client.get(f"/items/new/?category={self.cables.pk}")
        self.assertContains(page, f'<button name="template" value="{self.filament.pk}">')
        self.assertContains(page, "asks for: Material, Diameter, Color")

    def test_use_it_asks_for_the_category_first(self):
        page = self.client.get(f"/items/new/?template={self.filament.pk}")
        self.assertContains(page, "to start from the template")
        self.assertContains(page, f"?template={self.filament.pk}&amp;category={self.cables.pk}")
        page = self.client.get(f"/items/new/?template={self.filament.pk}&category={self.cables.pk}")
        self.assertContains(page, "Material")
        self.assertContains(page, 'name="name"')

    def test_the_typed_name_is_kept(self):
        at = {"category": self.cables.pk, "template": self.filament.pk}
        self.assertContains(self.client.get("/items/new/", {**at, "name": "Red spool"}), 'value="Red spool"')
        page = self.client.get("/items/new/", {**at, "name": "fila"})  # typed to find the template
        self.assertNotContains(page, 'value="fila"')
        self.assertContains(page, "From the template <bdi>Filament</bdi>")

    def test_something_with_the_name_of_the_template_does_not_get_in_the_way(self):
        services.create_product(CLI, category=self.cables, name="Filament")
        page = self.client.get("/items/new/", {"category": self.cables.pk, "template": self.filament.pk})
        self.assertContains(page, "Starting something new")
        page = self.client.post("/items/new/", {"category": self.cables.pk, "template": self.filament.pk, "name": ""})
        self.assertContains(page, "Starting something new")
        self.assertContains(page, f'name="template" value="{self.filament.pk}"')


class OwnChoices(AppTestCase):
    """Two items can both have a “Type”. What was typed for one is never offered for the other."""

    def setUp(self):
        self.cables = self.counted()
        self.sign_in(self.standard)

    def typed(self, name, *types, level="version", **more):
        product = setups.create_product(CLI, name=name, category=self.cables, setup={"attributes": [
            {"label": "Type", "kind": "choice", "level": level, "required": True, **more}]},
            values={"Type": types[0]} if level == "item" else {})
        for value in types if level == "version" else ():
            variant = setups.version_for(CLI, product, {product.own_attributes()[0].key: value})
            services.add_items(CLI, product, stock=[(self.shelf, 1)], variant=variant)
        return product

    def choices(self, product):
        return [c["name"] for c in Product.objects.get(pk=product.pk).own_attributes()[0].choices]

    def test_what_is_typed_stays_with_its_item(self):
        cable, drill, box = self.typed("Cable", "USB-C", "HDMI"), self.typed("Drill bit", "Wood", "Stone"), \
            self.typed("Box", "Cardboard", level="item")
        self.assertEqual([self.choices(p) for p in (cable, drill, box)], [["USB-C", "HDMI"], ["Wood", "Stone"], ["Cardboard"]])
        for page in (f"/items/new/?model={cable.pk}", f"/models/{cable.pk}/edit/", f"/models/{cable.pk}/settings/"):
            page = self.client.get(page)
            self.assertContains(page, "USB-C")
            for other in ("Wood", "Stone", "Cardboard"):
                self.assertNotContains(page, other)

    def test_a_new_type_starts_with_nothing(self):
        self.typed("Cable", "USB-C", "HDMI")
        product = setups.create_product(CLI, name="Glue", category=self.cables)
        services.add_items(CLI, product, stock=[(self.shelf, 1)])
        product = setups.add_details(CLI, product, [detail("type", "Wood", old="Paper")])
        self.assertEqual(self.choices(product), ["Paper"])
        self.assertNotContains(self.client.get(f"/items/new/?model={product.pk}"), "HDMI")

    def test_a_choice_can_be_taken_out(self):
        cable, drill = self.typed("Cable", "USB-C", choices=["USB-C", "VGA"]), self.typed("Drill bit", "Wood", choices=["VGA"])
        setup = setups.setup_of(cable)
        setup["attributes"][0]["choices"] = [{"name": "USB-C", "colour": ""}]
        setups.change_setup(CLI, cable, setup)
        self.assertEqual((self.choices(cable), self.choices(drill)), (["USB-C"], ["VGA", "Wood"]))
        self.assertEqual(AuditEvent.objects.filter(action="product.setup").order_by("-pk").first().changes,
                         {"choices of Type": [["USB-C", "VGA"], ["USB-C"]]})

    def test_a_pack_keeps_them_apart(self):
        self.typed("Cable", "USB-C", "HDMI")
        self.typed("Drill bit", "Wood")
        self.sign_in(self.manager)
        content = packs.read_json(self.client.post("/manage/packs/share/", {"name": "All", "models": "on"}).content)
        Item.objects.all().delete()
        Product.objects.all().delete()
        packs.take_over(CLI, content, None, [e["key"] for e in packs.plan(CLI, content)["models"]])
        self.assertEqual({p.name: self.choices(p) for p in Product.objects.all()},
                         {"Cable": ["USB-C", "HDMI"], "Drill bit": ["Wood"]})

    def test_a_shared_list_is_divided(self):
        """What the update does with a list that is mixed up already."""
        cable, drill = self.typed("Cable", "USB-C"), self.typed("Drill bit", "Wood")
        box = self.typed("Box", "Paper", level="item")
        label = setups.create_product(CLI, name="Label", category=self.cables, setup={"tracking": "pieces", "attributes": [
            {"label": "Type", "kind": "choice", "level": "piece"}, {"label": "Shade", "kind": "colour", "level": "piece"}]})
        services.add_items(CLI, label, stock=[(self.shelf, 1)], extra={label.own_attributes()[0].key: "stone"})
        template = Template.objects.create(name="Bits", setup=setups.clean_setup({"attributes": [
            {"label": "type", "kind": "choice", "choices": ["Metal"]}]}))
        Product.objects.filter(pk=drill.pk).update(template=template)
        ProductAttribute.objects.update(choices=[])
        mixed = [{"name": name, "colour": ""} for name in ("HDMI", "USB-C", "Metal", "Wood", "Stone", "Paper")]
        shades = [{"name": "Red", "colour": "red"}, {"name": "Teal", "colour": ""}]
        give_own_choices(ProductAttribute, Variant, Item, {
            Attribute.objects.get(label="Type").pk: mixed, Attribute.objects.get(label="Shade").pk: shades})
        self.assertEqual([self.choices(p) for p in (cable, drill, box, label)],
                         [["USB-C"], ["Metal", "Wood"], ["Paper"], ["Stone"]])
        # Only one item uses this one, so nothing in it can come from another.
        self.assertEqual(ProductAttribute.objects.get(attribute__label="Shade").choices, shades)

    def test_an_older_inventory_backup_is_divided_too(self):
        cable, drill = self.typed("Cable", "USB-C"), self.typed("Drill bit", "Wood")
        path = archives.export_inventory(CLI)
        self.addCleanup(lambda: path.unlink(missing_ok=True))
        with zipfile.ZipFile(path) as archive:
            parts = {name: archive.read(name) for name in archive.namelist()}
        rows, manifest = json.loads(parts["data.json"]), json.loads(parts["manifest.json"])
        for row in rows:  # as it was written before
            if row["model"] == "inventory.productattribute":
                del row["fields"]["choices"]
            elif row["model"] == "inventory.attribute":
                row["fields"]["choices"] = [{"name": name, "colour": ""} for name in ("USB-C", "Wood")]
        parts["data.json"] = json.dumps(rows).encode()
        manifest["migrations"].remove(archives.OWN_CHOICES)
        manifest["data"] = hashlib.sha256(parts["data.json"]).hexdigest()
        parts["manifest.json"] = json.dumps(manifest)
        with zipfile.ZipFile(path, "w") as archive:
            for name, content in parts.items():
                archive.writestr(name, content)
        archives.restore_inventory(CLI, path)
        self.assertEqual((self.choices(cable), self.choices(drill)), (["USB-C"], ["Wood"]))
