"""Categories, models and pieces: what is asked for, how pieces are added, found, split and grouped, and lending."""
import io
from datetime import timedelta

from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from PIL import Image

from audit.models import AuditEvent
from core.actor import Actor
from inventory import csv_io, services
from inventory.models import Category, Group, Item, Loan, Location, Product, SavedFilter, Stock
from inventory.search import find_items, find_models, with_pieces

from .helpers import CLI, AppTestCase


def picture(size=(900, 600), kind="JPEG"):
    out = io.BytesIO()
    Image.new("RGB", size, "teal").save(out, kind)
    return SimpleUploadedFile("photo.jpg", out.getvalue())


class LaptopTestCase(AppTestCase):
    """A category where an administrator made everything strict."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.laptops = services.save_entry(
            CLI, Category, name="Laptops", serial_numbers="required", need_manufacturer="required", details=[
                {"label": "Warranty until", "kind": "date", "required": True},
                {"label": "Memory", "kind": "number"}])
        cls.warranty, cls.memory = cls.laptops.fields.all()

    def make_laptop(self, serial, **values):
        return self.make_item("ThinkPad", 1, **{
            "category": self.laptops, "piece": None, "serial_number": serial, "manufacturer": "Lenovo",
            "extra": {self.warranty.key: "2028-03-31"}, **values})


class CategoryDecides(LaptopTestCase):
    def test_only_the_name_is_needed_by_default(self):
        for category in Category.objects.exclude(pk=self.laptops.pk):
            product = services.create_product(CLI, name="Something", category=category)
            self.assertEqual(len(services.add_items(CLI, product, stock=[(self.shelf, 1)])), 1)

    def test_an_administrator_can_demand_more(self):
        with self.assertRaises(ValidationError) as caught:
            self.make_laptop("S1", manufacturer="")
        self.assertEqual(set(caught.exception.message_dict), {"manufacturer"})
        for value, ok in (("", False), ("soon", False), ("2028-02-30", False), ("2028-02-28", True)):
            try:
                self.make_laptop(f"S{value}", extra={self.warranty.key: value, "999": "ignored"})
                worked = True
            except ValidationError as exc:
                self.assertIn(f"x_{self.warranty.key}", exc.message_dict)
                worked = False
            self.assertEqual(worked, ok, value)
        self.assertEqual(Item.objects.get().extra, {self.warranty.key: "2028-02-28"})
        self.assertEqual(find_items(text="2028-02-28").count(), 1)

    def test_serial_numbers_are_unique_and_a_piece_is_one(self):
        item = self.make_laptop("PF-1")
        for call in (lambda: self.make_laptop("pf-1"), lambda: self.make_laptop(""),
                     lambda: self.make_item("ThinkPad", 2, category=self.laptops, serial_number="PF-2", piece=True),
                     lambda: services.adjust_stock(CLI, item, self.shelf, 1),
                     lambda: services.update_item(CLI, item, stock=[(self.shelf, 1), (self.box, 1)]),
                     lambda: services.update_item(CLI, item, serial_number="")):
            with self.assertRaises(ValidationError):
                call()
        self.assertEqual(Stock.objects.get().quantity, 1)

    def test_a_new_rule_does_not_block_old_items(self):
        item = self.make_item()
        services.save_entry(CLI, Category, self.category, need_part_number="required")
        services.update_item(CLI, item, name="Catalyst 9300", notes="still fine")
        services.update_item(CLI, item, part_number="PN-1")
        with self.assertRaises(ValidationError):  # but once it is there, it can't be emptied again
            services.update_item(CLI, item, part_number="")

    def test_requiring_serial_numbers_later_checks_what_is_there(self):
        item = self.make_item(quantity=2)
        services.take(CLI, item, self.shelf, 1, person="Khalid", reason="Repair")  # one here, one out: still two
        with self.assertRaisesMessage(ValidationError, "more than 1 piece"):
            services.save_entry(CLI, Category, self.category, serial_numbers="required")
        services.give_back(CLI, item.loans.get())
        first, second = services.split_item(CLI, item)
        with self.assertRaisesMessage(ValidationError, "no serial number"):
            services.save_entry(CLI, Category, self.category, serial_numbers="required")
        services.set_serial_numbers(CLI, item.product, {first.pk: "S1", second.pk: "S2"})
        services.save_entry(CLI, Category, self.category, serial_numbers="required")

    def test_counted_categories_have_no_serial_numbers(self):
        pens = Category.objects.get(name="Stationery")
        with self.assertRaises(ValidationError):
            services.save_entry(CLI, Category, pens, tracking="counted", serial_numbers="required")
        product = services.create_product(CLI, name="Pen", category=pens)
        with self.assertRaisesMessage(ValidationError, "only counted"):
            services.add_items(CLI, product, stock=[(self.shelf, 1)], serials=["S1"])

    def test_removing_a_detail_keeps_items_editable(self):
        item = self.make_laptop("PF-1")
        services.save_entry(CLI, Category, self.laptops, details=[])
        self.assertEqual(services.update_item(CLI, item, notes="ok", extra={}).extra, {})

    def test_moving_a_model_carries_its_details(self):
        item = self.make_laptop("PF-1")
        tablets = services.save_entry(CLI, Category, name="Tablets", serial_numbers="optional",
                                      details=[{"label": "warranty UNTIL", "kind": "date"}])
        services.update_item(CLI, item, extra={self.memory.key: "16"})
        services.update_product(CLI, item.product, category=tablets)
        item.refresh_from_db()
        self.assertEqual(item.extra, {tablets.fields.get().key: "2028-03-31"})
        self.assertIn("Memory: 16", item.notes)

    def test_scanned_in_things_never_need_anything(self):
        for category in Category.objects.all():
            services.save_entry(CLI, Category, category, serial_numbers="required")
        item = services.put_in_new(CLI, self.box, "Mystery", 3)
        self.assertEqual((item.category.serial_numbers, item.groups.get().name), ("hidden", "Unsorted"))


class Pieces(AppTestCase):
    def test_five_at_once_get_numbers_and_the_first_serials(self):
        made = self.make_pieces(5, serials=["A1", "", "A2"], groups=[self.group])
        self.assertEqual([str(i) for i in made], [f"FortiGate 40F #{n}" for n in range(1, 6)])
        self.assertEqual([i.serial_number for i in made], ["A1", "A2", "", "", ""])
        self.assertEqual(Product.objects.with_totals().get().total, 5)
        self.assertEqual(self.group.items.count(), 5)

    def test_mistakes_add_nothing(self):
        self.make_pieces(1, serials=["A1"])
        product = Product.objects.get()
        for quantity, serials, words in ((1, ["B1", "B2"], "2 serial numbers for 1"), (3, ["B1", "b1"], "twice"),
                                         (2, ["B1", "a1"], "already recorded"), (201, [], "up to 200")):
            with self.assertRaisesMessage(ValidationError, words):
                self.make_pieces(quantity, product, serials=serials)
        self.assertEqual(Item.objects.count(), 1)

    def test_a_number_is_never_used_again(self):
        first, second = self.make_pieces(2)
        services.delete_item(CLI, second)
        third, = self.make_pieces(1, first.product)
        self.assertEqual(third.number, 3)
        services.delete_item(CLI, first)
        services.delete_item(CLI, third)
        self.assertEqual(self.make_pieces(1, Product.objects.get())[0].number, 4)

    def test_counted_things_are_topped_up(self):
        paper = services.create_product(CLI, name="Paper", category=Category.objects.get(name="Stationery"))
        for groups in ((), (), [self.group]):
            services.add_items(CLI, paper, stock=[(self.shelf, 10)], groups=groups)
        self.assertEqual(sorted(Item.objects.with_totals().values_list("total", flat=True)), [10, 20])

    def test_the_same_details_are_one_model(self):
        one = self.make_item("Paper", manufacturer="Double A")
        two = self.make_item("paper", manufacturer="DOUBLE A", notes="other shelf")
        box = self.make_item("Paper", manufacturer="Double A", unit="box")
        self.assertEqual(one.product, two.product)
        self.assertNotEqual(one.product, box.product)
        with self.assertRaises(ValidationError):
            services.update_product(CLI, box.product, unit="pcs")

    def test_shared_details_change_for_all(self):
        made = self.make_pieces(2)
        services.update_product(CLI, made[0].product, manufacturer="Fortinet")
        self.assertEqual({i.manufacturer for i in Item.objects.with_product()}, {"Fortinet"})
        event = AuditEvent.objects.first()
        self.assertEqual((event.action, event.changes), ("product.updated", {"manufacturer": ["", "Fortinet"]}))

    def test_scanning_a_piece_into_a_box_moves_it(self):
        item = self.make_pieces(1)[0]
        self.sign_in(self.standard)
        self.client.post(f"/b/{self.box.pk}/do/put", {"item": item.pk, "amount": 1})
        self.assertEqual({s.location: s.quantity for s in item.stock.all()}, {self.shelf: 0, self.box: 1})

    def test_split_keeps_the_label_and_the_places(self):
        item = self.make_item(quantity=2, groups=[self.group], notes="spare")
        services.adjust_stock(CLI, item, self.box, 1)
        pieces = services.split_item(CLI, item)
        self.assertEqual(pieces[0].pk, item.pk)
        self.assertEqual(sorted(str(p.stock.get(quantity=1).location) for p in pieces),
                         sorted([str(self.shelf), str(self.shelf), str(self.box)]))
        self.assertEqual({(p.groups.get(), p.notes) for p in pieces}, {(self.group, "spare")})
        self.assertEqual(Product.objects.with_totals().get().total, 3)
        with self.assertRaisesMessage(ValidationError, "already one piece"):
            services.split_item(CLI, pieces[0])

    def test_split_leaves_what_is_lent(self):
        item = self.make_item(quantity=3)
        services.take(CLI, item, self.shelf, 1, person="Khalid", reason="Repair")
        self.assertEqual(len(services.split_item(CLI, item)), 2)
        item.refresh_from_db()
        self.assertFalse(item.is_piece)
        services.give_back(CLI, item.loans.get())
        self.assertEqual(Product.objects.with_totals().get().total, 3)

    def test_sorting_a_scanned_in_thing_into_a_model(self):
        model = self.make_pieces(1)[0].product
        item = services.put_in_new(CLI, self.box, "fortigate thing", 1)
        services.update_item(CLI, item, product=model, groups=[])
        item = Item.objects.get(pk=item.pk)
        self.assertEqual((str(item), item.groups.count()), ("FortiGate 40F #2", 0))
        self.assertFalse(Product.objects.filter(name="fortigate thing").exists())

    def test_deleting_a_model_deletes_everything_in_it(self):
        made = self.make_pieces(3)
        services.take(CLI, made[0], self.shelf, 1, person="Khalid", reason="Repair")
        with self.assertRaisesMessage(ValidationError, "Khalid still has"):
            services.delete_product(CLI, made[0].product)
        services.give_back(CLI, made[0].loans.get())
        services.delete_product(CLI, made[0].product)
        self.assertFalse(Item.objects.exists() or Product.objects.exists())
        self.assertEqual(AuditEvent.objects.filter(action="item.deleted").count(), 3)


class Pages(AppTestCase):
    """The same things through the browser."""

    def post(self, user=None, path="/items/new/", **data):
        client = self.sign_in(user or self.standard, self.client_class())
        return client.post(path, {
            "name": "FortiGate 40F", "category": self.category.pk, "model": "new", "unit": "pcs",
            "stock-TOTAL_FORMS": 1, "stock-INITIAL_FORMS": 0, "stock-0-location": self.shelf.pk,
            "stock-0-quantity": 1, **data})

    def test_add_five_then_five_more(self):
        response = self.post(serials="A1\n A2 \n\nA3", **{"stock-0-quantity": 5})
        product = Product.objects.get()
        self.assertRedirects(response, f"/models/{product.pk}/")
        self.assertEqual(sorted(Item.objects.values_list("serial_number", flat=True)), ["", "", "A1", "A2", "A3"])
        self.sign_in(self.standard)
        self.client.post(f"/models/{product.pk}/edit/", {
            "name": product.name, "category": self.category.pk, "photo": picture()})
        page = self.client_class()
        self.sign_in(self.viewer, page)
        self.assertEqual(page.get(f"/models/{product.pk}/picture/")["Content-Type"], "image/jpeg")
        self.post(model=product.pk, name="", category="", serials="B1\nB2", **{"stock-0-quantity": ""})
        self.assertEqual((Product.objects.count(), Item.objects.count()), (1, 7))
        self.post(name="fortigate 40f")  # typed again instead of chosen: still the same model
        self.assertEqual((Product.objects.count(), Item.objects.count()), (1, 8))

    def test_without_any(self):
        services.create_product(CLI, name="FortiGate 40F", category=self.category)
        self.assertContains(self.sign_in(self.viewer, self.client_class()).get("/items/?stock=never"), "Never added")

    def test_problems_are_explained(self):
        for data, words in (({"category": ""}, "Choose a category"), ({"name": ""}, "Type what it is"),
                            ({"stock-0-quantity": ""}, "Say how many"),
                            ({"serials": "A\nB"}, "2 serial numbers for 1 piece"),
                            ({"category": "new"}, "Give the new category a name"),
                            ({"stock-0-location": "new"}, "Say which room")):
            self.assertContains(self.post(**data), words)
        self.assertFalse(Product.objects.exists())

    def test_new_category_group_and_location_on_the_way(self):
        self.post(category="new", new_category="Radios", new_category_tracking="pieces", new_category_image=picture(),
                  groups=self.group.pk, **{"stock-0-location": "new", "stock-0-new_room": "Roof",
                                            "stock-0-new_spot": "Rack 1", "stock-0-quantity": 2})
        item = Item.objects.get(number=2)
        self.assertEqual((str(item.category), str(item.groups.get()), str(item.stock.get().location)),
                         ("Radios", "Spares", "Roof, Rack 1"))
        self.assertEqual(Image.open(item.category.image.open()).size, (320, 320))
        self.post(**{"stock-0-location": "new", "stock-0-new_room": "roof",
                                            "stock-0-new_spot": "rack 1"})
        self.assertEqual(Location.objects.filter(room__iexact="roof").count(), 1)

    def test_a_mistake_leaves_nothing_behind(self):
        self.make_pieces(1, serials=["A2"])
        page = self.post(name="Radio", category="new", new_category="Radios", new_category_tracking="pieces",
                         serials="A1\nA2", **{"stock-0-quantity": 2})
        self.assertContains(page, "already recorded")
        self.assertFalse(Category.objects.filter(name="Radios").exists() or Product.objects.filter(name="Radio").exists())

    def test_only_with_the_permission(self):
        adder = self.make_user("adder", "view-only", extra=["items.add"])
        page = self.sign_in(adder, self.client_class()).get("/items/new/")
        for text in ("+ New location", "id_new_group", "New category"):
            self.assertNotContains(page, text)
        self.post(adder, category="new", new_category="Sneaky")
        self.post(adder, **{"stock-0-location": "new", "stock-0-new_room": "Roof"})
        self.assertFalse(Item.objects.exists() or Category.objects.filter(name="Sneaky").exists())
        self.post(adder, new_group="Sneaky")  # the rest is saved, but no group is made
        self.assertFalse(Group.objects.filter(name="Sneaky").exists())

    def test_links_fill_in_the_form(self):
        services.update_product(CLI, self.make_pieces(1)[0].product, usual_location=self.box)
        product = Product.objects.get()
        client = self.sign_in(self.standard, self.client_class())
        page = client.get(f"/items/new/?model={product.pk}")
        self.assertContains(page, f'name="model" value="{product.pk}"')
        self.assertContains(page, f'<option value="{self.box.pk}" selected>')
        self.assertContains(client.get(f"/b/{self.box.pk}/put?q=forti"),
                            f"/items/new/?model={product.pk}&amp;place={self.box.pk}")
        self.assertContains(client.get(f"/b/{self.box.pk}/put?q=Radio"), f"/items/new/?name=Radio&amp;place={self.box.pk}")
        page = client.get(f"/items/new/?name=Radio&place={self.shelf.pk}")
        self.assertContains(page, f"?category={self.category.pk}&amp;name=Radio&amp;place={self.shelf.pk}")
        page = client.get(f"/items/new/?category={self.category.pk}&name=Radio&place={self.shelf.pk}&start=1")
        self.assertContains(page, 'value="Radio"')
        self.assertContains(page, f'<option value="{self.shelf.pk}" selected>')

    def test_edit_one_of_several(self):
        first, second = self.make_pieces(2)
        page = self.sign_in(self.standard, self.client_class()).get(f"/items/{first.pk}/edit/")
        self.assertContains(page, "the same for all 2")
        self.assertNotContains(page, 'name="manufacturer"')
        self.post(path=f"/items/{first.pk}/edit/", model=first.product_id, version=first.version, serial_number="S1",
                  about="Scratched", groups=[self.group.pk], name="ignored",
                  **{"stock-0-location": "new", "stock-0-new_room": "Roof"})
        first.refresh_from_db()
        self.assertEqual((str(first), first.serial_number, first.description, first.groups.get(),
                          str(first.stock.get().location)), ("FortiGate 40F #1", "S1", "Scratched", self.group, "Roof"))
        second.refresh_from_db()
        self.assertEqual(second.version, 1)

    def test_edit_the_only_one_changes_the_model_too(self):
        item = self.make_item()
        services.save_entry(CLI, Category, name="Routers", serial_numbers="optional")
        self.post(path=f"/items/{item.pk}/edit/", model=item.product_id, version=item.version,
                  model_version=item.product.version, name="ISR 1100", manufacturer="Cisco",
                  category=Category.objects.get(name="Routers").pk, **{"stock-0-quantity": 5})
        item = Item.objects.get()
        self.assertEqual((item.name, item.manufacturer, str(item.category)), ("ISR 1100", "Cisco", "Routers"))

    def test_opening_a_scanned_in_thing_and_saving_sorts_it(self):
        item = services.put_in_new(CLI, self.box, "Odd", 1)
        self.assertContains(self.sign_in(self.standard, self.client_class()).get(f"/items/{item.pk}/edit/"),
                            "put in by scanning")
        self.post(path=f"/items/{item.pk}/edit/", model=item.product_id, version=item.version, name="Proper name")
        self.assertEqual((item.groups.count(), Product.objects.get().name), (0, "Proper name"))

    def test_model_pages(self):
        made = self.make_pieces(3)
        address = f"/models/{made[0].product_id}/"
        client = self.sign_in(self.standard, self.client_class())
        self.assertContains(client.get(address), "3 without one")
        client.post(f"{address}serials/", {f"serial_{made[0].pk}": "S1", f"serial_{made[1].pk}": ""})
        self.assertEqual(Item.objects.get(pk=made[0].pk).serial_number, "S1")
        self.assertContains(client.post(f"{address}serials/", {f"serial_{made[1].pk}": "s1"}), "already recorded")
        client.post(f"{address}edit/", {"name": "FortiGate 60F", "category": self.category.pk, "unit": "pcs", "version": 99})
        client.post(f"{address}edit/", {"name": "FortiGate 60F", "category": self.category.pk, "unit": "pcs", "version": 1})
        self.assertEqual(Product.objects.get().name, "FortiGate 60F")
        client.post(f"{address}archive/", {"archive": "1"}, follow=True)
        self.assertNotContains(client.get("/items/"), "FortiGate")
        self.assertContains(client.get("/items/?archived=1"), "FortiGate")
        client.post(f"{address}archive/", {"archive": "0"})
        client.post(f"{address}delete/")
        self.assertFalse(Product.objects.exists())

    def test_split_and_groups_from_the_browser(self):
        item, other = self.make_item(quantity=3), self.make_item("Other")
        client = self.sign_in(self.standard, self.client_class())
        client.post(f"/items/{item.pk}/split/")
        ids = ",".join(str(i.pk) for i in item.product.items.all())
        self.assertContains(client.post("/items/groups/", {"item": [ids, other.pk]}), "Groups for 4 items")
        client.post("/items/groups/", {"items": f"{ids},{other.pk}", "save": "1", "add": self.group.pk, "new_group": "Kit"})
        self.assertEqual({g.name: g.items.count() for g in Group.objects.all()}, {"Spares": 4, "Kit": 4})
        client.post("/items/groups/", {"items": other.pk, "save": "1", "remove": self.group.pk})
        self.assertEqual(self.group.items.count(), 3)

    def test_replacing_and_removing_a_picture(self):
        category = services.save_entry(CLI, Category, name="Pic", image=picture())
        first = category.image.name
        self.sign_in(self.standard)
        data = {"name": "Pic", "icon": "package", "colour": "blue", "serial_numbers": "hidden", "tracking": "counted",
                **{f"need_{n}": "optional" for n in ("description", "manufacturer", "model_number", "part_number")},
                "own-TOTAL_FORMS": 0, "own-INITIAL_FORMS": 0}
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(f"/manage/categories/{category.pk}/", {**data, "image": picture(kind="PNG")})
        category.refresh_from_db()
        self.assertNotEqual(category.image.name, first)
        self.assertFalse(category.image.storage.exists(first))
        self.client.post(f"/manage/categories/{category.pk}/", {**data, "remove_image": "on"})
        category.refresh_from_db()
        self.assertFalse(category.image)



class CombinedFilters(AppTestCase):
    def setUp(self):
        self.gates = self.make_pieces(3, serials=["S1"])
        services.update_product(CLI, self.gates[0].product, manufacturer="Fortinet")
        self.switch = self.make_item(manufacturer="Cisco", groups=[self.group], location=self.box)
        services.change_groups(CLI, self.gates[:2], add=[self.group])
        services.take(CLI, self.gates[1], self.shelf, 1, person="Khalid", reason="Repair")

    def test_all_of_them_together(self):
        product = self.gates[0].product
        everything = {"category": self.category.pk, "brand": "fortinet", "model": product.pk, "group": self.group.pk}
        self.assertEqual([*find_items(**everything, stock="lent", serial="missing")], [self.gates[1]])
        self.assertEqual([*find_items(**everything, stock="in", serial="known", location=self.shelf.pk)], [self.gates[0]])
        self.assertFalse(find_items(**everything, location=self.box.pk).exists())
        self.assertEqual({*find_items(group=self.group.pk)}, {self.switch, *self.gates[:2]})

    def test_a_row_shows_only_what_matches(self):
        filters = {"group": self.group.pk, "brand": "Fortinet"}
        row = with_pieces(find_models(**filters), filters).get()
        self.assertEqual((row.total, row.whole, row.records, row.everything, row.shown), (1, 2, 2, 3, self.gates[:2]))

    def test_missing_serial_numbers_only_where_they_belong(self):
        self.make_item("Pen", category=Category.objects.get(name="Stationery"))
        self.assertEqual({i.name for i in find_items(serial="missing")}, {"FortiGate 40F", "Catalyst 9200"})

    def test_low_stock_belongs_to_the_model(self):
        services.update_product(CLI, self.gates[0].product, low_stock_at=2)
        self.assertEqual(find_models(stock="low").get(), self.gates[0].product)
        services.update_product(CLI, self.gates[0].product, low_stock_at=1)
        self.assertFalse(find_models(stock="low").exists())

    def test_saved_filters_are_personal_and_tidy(self):
        client = self.sign_in(self.viewer, self.client_class())
        client.post("/items/filters/", {"name": "Lent gates", "query": f"group={self.group.pk}&stock=lent&evil=1&page=9"})
        saved = SavedFilter.objects.get()
        self.assertEqual((saved.user, saved.query), (self.viewer, f"group={self.group.pk}&stock=lent"))
        self.assertContains(client.get("/items/"), "Lent gates")
        client.post("/items/filters/", {"name": "lent GATES", "query": "stock=lent"})
        self.assertEqual(SavedFilter.objects.get().query, "stock=lent")
        client.post("/items/filters/", {"name": "Empty", "query": ""})
        other = self.sign_in(self.admin, self.client_class())
        self.assertNotContains(other.get("/items/"), "GATES")
        self.assertEqual(other.post(f"/items/filters/{saved.pk}/delete/").status_code, 404)
        client.post(f"/items/filters/{saved.pk}/delete/")
        self.assertFalse(SavedFilter.objects.exists())


class PiecesInSpreadsheets(LaptopTestCase):
    def test_round_trip(self):
        self.make_laptop("PF-1", groups=[self.group], description="Two USB-C ports")
        self.make_pieces(3, serials=["S1"], groups=[self.group])
        services.create_product(CLI, name="Nothing yet", category=self.category)
        services.update_item(CLI, Item.objects.get(product__name="FortiGate 40F", number=2), description="Scratched")
        out = io.StringIO()
        csv_io.export_csv(CLI, out)
        self.assertIn("Warranty until: 2028-03-31", out.getvalue())
        self.assertEqual(csv_io.import_csv(CLI, out.getvalue()), {"rows": 5, "created": 0, "updated": 0, "unchanged": 5})
        before = self.picture_of_everything()
        for product in Product.objects.all():
            services.delete_product(CLI, product)
        self.assertEqual(csv_io.import_csv(CLI, out.getvalue())["created"], 5)
        self.assertEqual(self.picture_of_everything(), before)

    @staticmethod
    def picture_of_everything():
        return [(str(i), i.serial_number, i.product.description, i.description, i.extra, [str(g) for g in i.groups.all()],
                 [str(s) for s in i.stock.all()]) for i in Item.objects.with_product()]

    def test_a_simple_file_is_enough(self):
        text = "name,category,quantity,room,spot,serial_number\nDell 5420,Laptops,1,Store,Shelf A2,S1\n"
        with self.assertRaisesMessage(ValidationError, "is required"):
            csv_io.import_csv(CLI, text)
        services.save_entry(CLI, Category, self.laptops, need_manufacturer="optional", details=[])
        csv_io.import_csv(CLI, text)
        self.assertEqual(str(Item.objects.get()), "Dell 5420 #1")
        csv_io.import_csv(CLI, text.replace("Shelf A2", self.box.spot))  # it moved
        self.assertEqual(Item.objects.get().stock.get(quantity=1).location, self.box)


class Lending(LaptopTestCase):
    def test_lend_and_return(self):
        item = self.make_item(quantity=5)
        self.sign_in(self.standard)
        due = timezone.localdate() + timedelta(days=7)
        self.client.post(f"/items/{item.pk}/take/", {"location": self.shelf.pk, "amount": 2, "who": "other", "person": "Khalid",
                                                     "back": "yes", "why": "Repair", "due": due})
        loan = Loan.objects.get()
        self.assertEqual((loan.person, loan.lent_by, item.stock.get().quantity), ("Khalid", self.standard, 3))
        self.assertEqual([*find_items(stock="lent")], [item])
        self.assertContains(self.client.get("/loans/"), "Khalid")
        self.client.post(f"/loans/{loan.pk}/return/", {"next": "loans"})
        self.client.post(f"/loans/{loan.pk}/return/", {"next": "loans"})  # pressing twice changes nothing
        self.assertEqual(item.stock.get().quantity, 5)
        self.assertEqual(list(AuditEvent.objects.filter(action__in=["item.given", "item.returned"])
                              .values_list("action", flat=True)), ["item.returned", "item.given"])

    def test_limits(self):
        item = self.make_item(quantity=1)
        with self.assertRaises(ValidationError):
            services.take(CLI, item, self.shelf, 2, person="Khalid", reason="Repair")
        with self.assertRaises(ValidationError):
            services.take(CLI, item, self.shelf, 1, person="Khalid", reason="Repair",
                          due=timezone.localdate() - timedelta(days=1))
        with self.assertRaises(PermissionDenied):
            services.take(Actor.web(self.viewer), item, self.shelf, 1, person="Khalid", reason="Repair")
        services.take(CLI, item, self.shelf, 1, person="Khalid", reason="Repair")
        for call in (lambda: services.delete_item(CLI, item), lambda: services.set_item_archived(CLI, item, True)):
            with self.assertRaisesMessage(ValidationError, "Khalid still has"):
                call()

    def test_a_lent_device_is_still_the_only_one(self):
        item = self.make_laptop("A1")
        services.take(CLI, item, self.shelf, 1, person="Khalid", reason="Repair")
        with self.assertRaises(ValidationError):
            services.adjust_stock(CLI, item, self.shelf, 1)
        services.put_in(CLI, self.box, item, 1)  # it turned up in a box, so it is back
        self.assertFalse(Loan.objects.open().exists())
        self.assertEqual(sum(s.quantity for s in item.stock.all()), 1)

    def test_overdue_shows_on_the_dashboard(self):
        item = self.make_item()
        services.take(CLI, item, self.shelf, 1, person="Khalid", reason="Repair")
        Loan.objects.update(due=timezone.localdate() - timedelta(days=1))
        self.sign_in(self.manager)
        self.assertContains(self.client.get("/"), "ask for these back")
        self.assertContains(self.client.get("/loans/"), "overdue")
