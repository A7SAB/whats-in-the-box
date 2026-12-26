"""The page Locations: several places or items at once, and taking it back."""
from django.core.exceptions import PermissionDenied, ValidationError

from accounts.models import Role
from audit.models import AuditEvent
from core.actor import Actor
from inventory import arranging, services
from inventory.models import Item, Location, Stock
from inventory.places import flat, tree

from .helpers import CLI, AppTestCase

HERE = "/manage/locations/"


def key(room, cabinet=""):
    return f"room={room}&cabinet={cabinet}"


class Rack(AppTestCase):
    """Lab with Rack 1, which holds five shelves. Next to it an office."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()

        def add(room, cabinet="", spot="", kind="place"):
            return services.save_entry(CLI, Location, room=room, cabinet=cabinet, spot=spot, kind=kind)
        cls.lab, cls.office = add("Lab"), add("Office")
        cls.rack = add("Lab", spot="Rack 1", kind="shelf")
        cls.shelves = [add("Lab", "Rack 1", f"Shelf {n}", "shelf") for n in range(7, 12)]

    def path(self, place):
        return str(Location.objects.get(pk=place.pk))

    def question(self, do, places, **more):
        return self.client.post(f"{HERE}together/", {"do": do, "n": [p.pk for p in places], **more})

    def answer(self, do, places, **more):
        return self.client.post(f"{HERE}together/", {"do": do, "n": ",".join(str(p.pk) for p in places), "sure": "1", **more},
                                follow=True)

    def take_back(self, page):
        return self.client.post(f"{HERE}undo/", {"id": page.context["done"]["id"]}, follow=True)


class Rules(Rack):
    def test_move_several_out_of_a_shelf_and_back(self):
        done = arranging.move_places(CLI, self.shelves, key("Lab"))
        self.assertEqual([self.path(p) for p in self.shelves], [f"Lab, Shelf {n}" for n in range(7, 12)])
        self.assertEqual(done["text"], "Moved Shelf 7, Shelf 8, Shelf 9, Shelf 10 and Shelf 11 to Lab.")
        self.assertEqual(AuditEvent.objects.filter(action="location.updated").count(), 5)
        arranging.undo(CLI, done)
        self.assertEqual(self.path(self.shelves[0]), "Lab, Rack 1, Shelf 7")

    def test_what_is_inside_goes_along_also_what_is_archived(self):
        services.set_entry_archived(CLI, self.shelves[0], True)
        done = arranging.move_places(CLI, [self.rack, self.shelves[1]], key("Office"))
        self.assertEqual([self.path(p) for p in (self.rack, *self.shelves[:2])],
                         ["Office, Rack 1", "Office, Rack 1, Shelf 7", "Office, Rack 1, Shelf 8"])
        arranging.undo(CLI, done)
        self.assertEqual([self.path(p) for p in (self.rack, self.shelves[0])], ["Lab, Rack 1", "Lab, Rack 1, Shelf 7"])

    def test_moves_that_are_refused(self):
        other = services.save_entry(CLI, Location, room="Office", spot="Shelf 7")
        for places, to, words in (
                ([self.lab], key("Office"), "Rooms can't"), ([self.rack], key("Lab", "Rack 1"), "inside itself"),
                ([self.shelves[0]], key("Office"), "There is already a “Shelf 7” in Office"),
                ([self.shelves[0]], key("Nowhere"), "Choose a place"), ([self.shelves[0]], "", "Choose a place"),
                ([self.shelves[0]], "new", "Give the new room")):
            with self.assertRaisesMessage(ValidationError, words):
                arranging.move_places(CLI, places, to)
        services.save_entry(CLI, Location, room="Office", spot="Rack 2", kind="cabinet")
        with self.assertRaisesMessage(ValidationError, "straight into a room"):
            arranging.move_places(CLI, [self.rack], key("Office", "Rack 2"))
        with self.assertRaisesMessage(ValidationError, "already a room"):
            arranging.move_places(CLI, [other], "new", "LAB")
        self.assertEqual(self.path(self.rack), "Lab, Rack 1")

    def test_a_new_room_goes_again_with_undo(self):
        done = arranging.move_places(CLI, self.shelves[:2], "new", "Garage")
        self.assertEqual(self.path(self.shelves[1]), "Garage, Shelf 8")
        arranging.undo(CLI, done)
        self.assertFalse(Location.objects.filter(room="Garage").exists())

    def test_a_place_with_others_in_it_stays(self):
        for call in (lambda: arranging.archive_places(CLI, [self.rack]), lambda: arranging.delete_places(CLI, [self.rack]),
                     lambda: services.delete_entry(CLI, self.lab), lambda: services.set_entry_archived(CLI, self.lab, True)):
            with self.assertRaisesMessage(ValidationError, "still has other places in it"):
                call()
        self.assertEqual(Location.objects.active().filter(room="Lab").count(), 7)

    def test_archive_with_items_and_undo(self):
        item = self.make_item(location=self.shelves[0], quantity=5)
        Stock.objects.create(item=item, location=self.office, quantity=2)
        with self.assertRaisesMessage(ValidationError, "Choose a place"):
            arranging.archive_places(CLI, [self.rack, *self.shelves])
        done = arranging.archive_places(CLI, [self.rack, *self.shelves], str(self.office.pk))
        self.assertEqual(item.stock.get(location=self.office).quantity, 7)
        self.assertEqual(Location.objects.active().filter(room="Lab").count(), 1)
        arranging.undo(CLI, done)
        self.assertEqual([item.stock.get(location=at).quantity for at in (self.office, self.shelves[0])], [2, 5])
        self.assertEqual(Location.objects.active().filter(room="Lab").count(), 7)

    def test_restoring_brings_back_what_it_is_in(self):
        arranging.archive_places(CLI, [self.lab, self.rack, *self.shelves])
        arranging.restore_place(CLI, self.shelves[2])
        self.assertEqual(set(Location.objects.active().filter(room="Lab").values_list("pk", flat=True)),
                         {self.lab.pk, self.rack.pk, self.shelves[2].pk})

    def test_delete_moves_the_items_first(self):
        piece = self.make_pieces(1, location=self.shelves[0])[0]
        archived = self.make_item("Old hub", location=self.shelves[1])
        services.set_item_archived(CLI, archived, True)
        arranging.delete_places(CLI, self.shelves[:2], str(self.office.pk))
        for item in (piece, archived):
            self.assertEqual([s.location for s in item.stock.all()], [self.office])
        self.assertFalse(Location.objects.filter(pk__in=[p.pk for p in self.shelves[:2]]).exists())

    def test_delete_keeps_what_the_records_need(self):
        used_up = self.make_item(location=self.shelves[0], quantity=1)
        services.adjust_stock(CLI, used_up, self.shelves[0], -1)
        piece = self.make_pieces(1, location=self.shelves[1])[0]
        services.move_stock(CLI, piece, self.shelves[1], self.office, 1)
        with self.assertRaisesMessage(ValidationError, "Shelf 7 can't be deleted"):
            arranging.delete_places(CLI, self.shelves[:2])
        self.assertEqual(Stock.objects.filter(location__in=self.shelves[:2]).count(), 2)
        arranging.delete_places(CLI, [self.shelves[1]])  # its piece is somewhere else now

    def test_delete_takes_what_is_archived_inside_along(self):
        arranging.archive_places(CLI, self.shelves)
        arranging.delete_places(CLI, [self.rack])
        self.assertEqual(Location.objects.filter(room="Lab").count(), 1)

    def test_undo_stops_when_something_changed(self):
        done = arranging.move_places(CLI, self.shelves, key("Office"))
        services.save_entry(CLI, Location, self.shelves[3], spot="Renamed")
        with self.assertRaisesMessage(ValidationError, "meanwhile"):
            arranging.undo(CLI, done)
        self.assertEqual(self.path(self.shelves[0]), "Office, Shelf 7")
        services.delete_entry(CLI, self.shelves[4])
        with self.assertRaisesMessage(ValidationError, "meanwhile"):
            arranging.undo(CLI, done)

    def test_someone_elses_thing_stays(self):
        item = self.make_item(location=self.shelves[0])
        Item.objects.filter(pk=item.pk).update(owner=self.manager, owner_name="manager")
        with self.assertRaises((ValidationError, PermissionDenied)):
            arranging.archive_places(Actor.web(self.standard), [self.shelves[0]], str(self.office.pk))
        self.assertFalse(Location.objects.get(pk=self.shelves[0].pk).is_archived)

    def test_adding(self):
        done = arranging.add_places(CLI, "shelf", count=3, to=key("Lab", "Rack 1"))
        for pk in done["added"]:
            self.assertEqual(self.path(Location(pk=pk)), f"Lab, Rack 1, Shelf {pk}")
        arranging.undo(CLI, done)
        self.assertEqual(Location.objects.filter(cabinet="Rack 1").count(), 5)
        for values in ({"count": 0}, {"count": 61}, {"count": 2, "name": "Same"}, {"name": "shelf 7"}):
            with self.assertRaises(ValidationError):
                arranging.add_places(CLI, "shelf", to=key("Lab", "Rack 1"), **values)
        with self.assertRaises(ValidationError):
            arranging.add_places(CLI, "place")

    def test_the_tree(self):
        services.save_entry(CLI, Location, room="items", spot="Crate", kind="box")  # a room without a record of its own
        services.save_entry(CLI, Location, room="items", cabinet="Case", spot="Box 1", kind="box")
        found = [(n.level, n.name, n.can_hold, bool(n.place)) for n in flat(tree(Location.objects.filter(room="items")))]
        self.assertEqual(found, [(0, "items", True, False), (1, "Case", True, False), (2, "Box 1", False, True),
                                 (1, "Crate", False, True)])


class Pages(Rack):
    def setUp(self):
        self.sign_in(self.standard)

    def test_the_list(self):
        services.save_entry(CLI, Location, room="items", spot="Crate", kind="box")
        page = self.client.get(HERE)
        self.assertContains(page, f'data-inside="{self.rack.pk},{",".join(str(p.pk) for p in self.shelves)}"')
        self.assertContains(page, "Crate")
        self.assertContains(page, "Add label", count=2)  # “items” and “Store” only exist in the names of their shelves

    def test_move_and_undo(self):
        self.assertContains(self.question("move", self.shelves), "They are here now")
        self.assertContains(self.answer("move", self.shelves), "Choose a place first.")
        page = self.answer("move", self.shelves, to=key("Lab"))
        self.assertContains(page, "Moved Shelf 7, Shelf 8")
        done = page.context["done"]
        self.assertNotContains(self.client.get(HERE), "Moved Shelf 7")  # said once
        self.assertContains(self.client.post(f"{HERE}undo/", {"id": done["id"]}, follow=True), "Everything is back")
        self.assertEqual(self.path(self.shelves[0]), "Lab, Rack 1, Shelf 7")
        self.assertContains(self.client.post(f"{HERE}undo/", {"id": done["id"]}, follow=True), "be undone any more")

    def test_the_other_questions(self):
        self.assertContains(self.question("move", [self.lab]), "Rooms can't be moved")
        self.assertContains(self.question("move", [self.lab, self.rack]), "Lab is a room and stays where it is")
        self.assertContains(self.question("archive", [self.rack]), "There are 5 other places inside")
        self.make_item(location=self.shelves[0])
        self.assertContains(self.question("delete", [self.rack, *self.shelves]), "1 item is still in Shelf 7")
        page = self.answer("delete", self.shelves, to=str(self.office.pk))
        self.assertFalse(page.context["done"]["can_undo"])
        self.assertContains(self.question("nonsense", [self.rack]), "", status_code=302)
        self.assertEqual(self.client.post(f"{HERE}together/", {"do": "move"}).status_code, 302)
        self.assertEqual(self.client.post(f"{HERE}together/", {"do": "move", "n": "x,9999999999,²"}).status_code, 302)

    def test_labels_for_what_is_ticked(self):
        page = self.client.post(f"{HERE}together/", {"do": "labels", "n": [p.pk for p in self.shelves]}, follow=True)
        self.assertContains(page, "5 labels")

    def test_kept_for_the_records(self):
        item = self.make_item(location=self.shelves[0], quantity=1)
        services.adjust_stock(CLI, item, self.shelves[0], -1)
        self.assertContains(self.question("delete", [self.shelves[0]]), "Archive instead")

    def test_edit(self):
        page = self.client.post(f"{HERE}{self.rack.pk}/", {"name": "Tall rack", "kind": "cabinet"}, follow=True)
        self.assertEqual(self.path(self.shelves[0]), "Lab, Tall rack, Shelf 7")
        self.take_back(page)
        self.assertEqual(self.path(self.shelves[0]), "Lab, Rack 1, Shelf 7")
        self.assertContains(self.client.post(f"{HERE}{self.lab.pk}/", {"name": "office"}), "There is already a “Office”")
        self.assertContains(self.client.post(f"{HERE}{self.lab.pk}/", {"name": ""}), "Give the room a name.")

    def test_add_several_and_a_room(self):
        self.assertContains(self.client.get(f"{HERE}new/?room=Lab&cabinet=Rack+1"), 'data-path="Lab, Rack 1" checked')
        page = self.client.post(f"{HERE}new/", {"kind": "box", "count": "3", "to": key("Lab")}, follow=True)
        self.assertEqual(Location.objects.filter(room="Lab", kind="box", cabinet="").count(), 3)
        self.take_back(page)
        self.assertFalse(Location.objects.filter(room="Lab", kind="box").exists())
        page = self.client.post(f"{HERE}new/", {"kind": "box", "count": "ten", "to": key("Lab")})
        self.assertContains(page, "between 1 and 60")
        self.client.post(f"{HERE}new/", {"kind": "place", "name": "Garage"})
        self.assertTrue(Location.objects.filter(room="Garage", spot="").exists())

    def test_items_of_one_place(self):
        cable, piece = self.make_item("Cable", location=self.lab), self.make_pieces(1, location=self.lab)[0]
        at = f"{HERE}{self.lab.pk}/items/"
        self.assertContains(self.client.get(at), "Tick Cable")
        both = {"item": [cable.pk, piece.pk]}
        self.assertContains(self.client.post(at, both), "Move 2 items out of Lab")
        self.assertContains(self.client.post(at, {**both, "sure": 1, f"amount_{cable.pk}": 9, "to": self.office.pk}),
                            "choose between 1 and 5")
        page = self.client.post(at, {**both, "sure": 1, f"amount_{cable.pk}": 3, "to": self.office.pk}, follow=True)
        self.assertContains(page, "Moved 2 items to Office.")
        self.assertEqual((cable.stock.get(location=self.lab).quantity, cable.stock.get(location=self.office).quantity), (2, 3))
        self.assertEqual(piece.stock.get(quantity=1).location, self.office)
        self.assertEqual(self.take_back(page).redirect_chain[-1][0], at)
        self.assertEqual((cable.stock.get(location=self.lab).quantity, piece.stock.get(quantity=1).location), (5, self.lab))

    def test_restore_and_delete_from_the_archive(self):
        arranging.archive_places(CLI, [self.rack, *self.shelves])
        self.client.post(f"{HERE.replace('locations/', '')}location/{self.shelves[0].pk}/action/", {"action": "restore"})
        self.assertFalse(Location.objects.get(pk=self.rack.pk).is_archived)
        self.answer("delete", [self.shelves[1]])
        self.assertFalse(Location.objects.filter(pk=self.shelves[1].pk).exists())

    def test_items_need_their_own_permission(self):
        role = Role.objects.get(slug="view-only")
        self.assertNotIn("stock.update", self.viewer.capabilities)
        person = self.make_user("arranger", role.slug)
        with self.assertRaises(PermissionDenied):
            arranging.move_items(Actor.web(person), self.lab, {1: 1}, str(self.office.pk))
