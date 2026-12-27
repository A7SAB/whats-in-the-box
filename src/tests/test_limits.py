"""How long texts may be: counted in one way, and refused instead of cut off."""

from django.core.exceptions import ValidationError
from django.test import SimpleTestCase

from core import limits
from inventory import csv_io, services
from inventory.models import Item, Location, Product, SavedFilter

from .helpers import CLI, AppTestCase


class Counting(SimpleTestCase):
    def test_a_line_break_is_one_character(self):
        self.assertEqual([limits.length(text) for text in ("a\r\nb", "a\nb", "é", "قطعة", "🤖")], [3, 3, 1, 4, 1])
        self.assertEqual(limits.check("a\r\nb", 3), "a\r\nb")
        with self.assertRaisesMessage(ValidationError, "Use up to 3 characters. This is 4."):
            limits.check("a\r\nbc", 3)


class Limits(AppTestCase):
    def setUp(self):
        self.sign_in(self.manager)

    def refuses(self, answer, most, length):
        self.assertContains(answer, f"Use up to {most} characters. This is {length}.")

    def test_notes_with_many_lines_fit_as_the_browser_counts_them(self):
        item = self.make_item()
        notes = "\r\n".join(["x" * 39] * 100)  # 3999 with one for each line break, and 4098 as the browser sends it
        services.update_item(CLI, item, notes=notes)
        services.update_product(CLI, item.product, description=notes)
        for change in (lambda: services.update_item(CLI, Item.objects.get(), notes=notes + "xx"),
                       lambda: services.update_product(CLI, Product.objects.get(), description=notes + "xx")):
            with self.assertRaisesMessage(ValidationError, "Use up to 4000 characters. This is 4001."):
                change()

    def test_places(self):
        room = "R" * 81
        new = {"kind": "place", "name": room, "count": 1}
        self.refuses(self.client.post("/manage/locations/new/", new), 80, 81)
        self.assertContains(self.client.post("/manage/locations/new/", new), f'value="{room}"')  # what was typed stays
        inside = {"kind": "box", "name": "", "count": 1, "to": "new", "new_room": room}
        self.refuses(self.client.post("/manage/locations/new/", inside), 80, 81)
        self.refuses(self.client.post(f"/manage/locations/{self.box.pk}/", {"name": room, "kind": "box"}), 80, 81)
        self.assertFalse(Location.objects.filter(room__startswith="RRR").exists())
        self.client.post("/manage/locations/new/", {**new, "name": f"  {room[1:]}  "})
        self.assertTrue(Location.objects.filter(room=room[1:]).exists())

    def test_a_new_item(self):
        name = "N" * 161
        for answer in (self.client.get("/items/new/", {"category": self.category.pk, "name": name, "start": 1}),
                       self.client.get("/items/new/", {"category": "new", "name": name}),
                       self.client.post(f"/b/{self.box.pk}/do/put", {"name": name, "amount": 1}, follow=True)):
            self.refuses(answer, 160, 161)
        self.assertFalse(Product.objects.exists())

    def test_combining_and_serial_numbers(self):
        category = self.counted()
        one, two = (services.create_product(CLI, name=name, category=category) for name in ("PLA red", "PLA blue"))
        page = self.client.post(f"/models/{one.pk}/combine/", {
            "name": "P" * 161, "label": "Color", "with": [two.pk], f"value_{one.pk}": "red", f"value_{two.pk}": "blue"})
        self.refuses(page, 160, 161)
        self.assertEqual(Product.objects.count(), 2)
        piece = self.make_pieces(1)[0]
        page = self.client.post(f"/models/{piece.product_id}/serials/", {f"serial_{piece.pk}": "S" * 121})
        self.refuses(page, 120, 121)

    def test_import(self):
        category = self.counted().name
        columns = {"name": 160, "manufacturer": 120, "model_number": 120, "part_number": 120, "unit": 20, "description": 4000,
                   "serial_number": 120, "notes": 4000, "room": 80, "cabinet": 80, "spot": 80, "batch": 80, "owner": 120}
        for column, most in columns.items():
            row = {"name": "Pump", "category": category, "quantity": "1", "room": "Lab", "cabinet": "C", "spot": "S",
                   column: "é" * (most + 1)}
            with self.subTest(column), self.assertRaises(ValidationError) as caught:
                csv_io.import_csv(CLI, f"{','.join(row)}\n{','.join(row.values())}\n", create_missing=True)
            self.assertIn(f"Use up to {most} characters. This is {most + 1}.", " ".join(caught.exception.messages), column)

    def test_a_filter_that_is_too_long_to_keep(self):
        page = self.client.post("/items/filters/", {"name": "Pumps", "query": f"q={'مضخة ' * 30}"}, follow=True)
        self.assertContains(page, "too long to save")
        self.assertFalse(SavedFilter.objects.exists())
