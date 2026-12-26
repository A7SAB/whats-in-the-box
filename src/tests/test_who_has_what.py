"""Taking things, giving them to people, what belongs to a person, and who may see the names."""
import io
from datetime import timedelta
from importlib import import_module

import pypdfium2
from django.apps import apps
from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models import Sum
from django.urls import reverse
from django.utils import timezone

from accounts import services as accounts
from accounts.models import Role
from audit.models import AuditEvent
from core.actor import Actor
from documents.models import Document
from inventory import services
from inventory.csv_io import export_csv, import_csv
from inventory.models import Item, Loan, Location, Product, Stock
from inventory.own_loans import end_own_loans
from inventory.search import find_items, find_models

from .helpers import CLI, AppTestCase

MINE = {"who": "me", "why": "Daily work"}
GIVE = {"who": "other", "person": "Khalid Harbi", "why": "Repair", "back": "yes"}
GONE = {**GIVE, "back": "no"}


def last_pdf():
    """The words in the newest document."""
    with pypdfium2.PdfDocument(bytes(Document.objects.latest("created_at").pdf)) as pdf:
        return " ".join(" ".join(page.get_textpage().get_text_bounded() for page in pdf).split())


class WhoHasWhat(AppTestCase):
    def setUp(self):
        self.me = Actor.web(self.standard)
        self.boss = Actor.web(self.manager)

    def other(self, name="colleague"):
        return self.make_user(name, "standard-user", full_name="Noura Saleh")

    @staticmethod
    def stock(item):
        return item.stock.aggregate(n=Sum("quantity"))["n"] or 0


class Taking(WhoHasWhat):
    def test_for_yourself(self):
        piece = self.make_pieces(2)[0]
        self.sign_in(self.standard)
        address = f"/items/{piece.pk}/take/"
        data = {"location": self.shelf.pk, "amount": 1}
        self.assertContains(self.client.post(address, {**data, "who": "me"}), "Choose what it is for.")
        self.assertContains(self.client.post(address, {**data, "who": "me", "why": "other"}), "Say in a few words")
        self.assertFalse(Loan.objects.exists())
        self.assertRedirects(self.client.post(address, {**data, **MINE}), f"/items/{piece.pk}/")
        loan = Loan.objects.get()
        self.assertEqual((loan.holder, loan.note, loan.for_good, self.stock(piece)), (self.standard, "Daily work", False, 0))
        self.assertContains(self.client.get("/mine/"), str(piece))
        self.assertContains(self.client.get("/items/"), "1 in use")
        self.assertEqual(AuditEvent.objects.filter(action="item.taken").get().actor, self.standard)

    def test_for_somebody_else(self):
        piece, friend = self.make_pieces(1)[0], self.other()
        self.sign_in(self.standard)
        address = f"/items/{piece.pk}/take/"
        data = {"location": self.shelf.pk, "amount": 1}
        for wrong, message in (({**GIVE, "person": ""}, "Choose who it is for"),
                               ({**GIVE, "back": ""}, "Say whether it is coming"),
                               ({**GIVE, "user": friend.pk}, "not both")):
            self.assertContains(self.client.post(address, {**data, **wrong}), message)
        self.client.post(address, {**data, **GIVE, "person": "", "user": friend.pk})
        loan = Loan.objects.get()
        self.assertEqual((loan.holder, loan.lent_by), (friend, self.standard))
        client = self.sign_in(friend, self.client_class())
        self.assertContains(client.get("/mine/"), str(piece))
        accounts.set_active(CLI, friend, False)
        friend.refresh_from_db()
        with self.assertRaises(ValidationError):
            services.take(self.me, self.make_item(), self.shelf, 1, holder=friend, reason="Repair")

    def test_given_out_leaves_the_lists(self):
        first, second = self.make_pieces(2)
        services.take(self.me, first, self.shelf, 1, person="Khalid Harbi", reason="Repair", for_good=True)
        self.assertEqual([*find_items()], [second])
        services.take(self.me, second, self.shelf, 1, person="Khalid Harbi", reason="Repair", for_good=True)
        self.assertFalse(find_items().exists() or find_models().exists())
        self.assertEqual(find_items(stock="given").count(), 2)
        self.sign_in(self.standard)
        self.assertEqual(self.client.get("/given/").status_code, 403)
        page = self.client.get("/items/?stock=given")
        self.assertNotContains(page, "FortiGate")
        client = self.sign_in(self.manager, self.client_class())
        self.assertContains(client.get("/given/"), "Khalid Harbi", count=2)
        services.give_back(self.me, Loan.objects.open().first())  # it came back after all
        self.assertEqual(find_items().count(), 1)

    def test_a_part_given_out_leaves_the_rest(self):
        item = self.make_item(quantity=5)
        services.take(self.me, item, self.shelf, 2, person="Khalid", reason="Repair", for_good=True)
        self.assertEqual([*find_items()], [item])
        self.assertEqual(Product.objects.with_totals().get().total, 3)

    def test_consumables_are_only_counted_down(self):
        item = self.make_item("Ties", category=self.counted(), location=self.box)
        self.sign_in(self.standard)
        page = self.client.post(f"/b/{self.box.pk}/do/take", {"item": item.pk, "amount": 2}, follow=True)
        self.assertContains(page, "3 left here")
        self.assertEqual((self.stock(item), Loan.objects.count()), (3, 0))
        self.assertEqual(AuditEvent.objects.first().action, "item.taken")
        with self.assertRaises(ValidationError):  # and other things never go without a name
            services.take_out(self.me, self.shelf, self.make_item(), 1)

    def test_several_at_once_and_undo(self):
        pieces = self.make_pieces(3, location=self.box)
        counted = self.make_item(location=self.box)
        at = f"/b/{self.box.pk}"
        self.sign_in(self.standard)
        self.assertContains(self.client.post(f"{at}/do/take", MINE), "Tick what you are taking")
        data = {"pick": [pieces[0].pk, pieces[1].pk, counted.pk], f"amount_{counted.pk}": 2, **GIVE}
        self.client.post(f"{at}/do/take", {**data, f"amount_{counted.pk}": 9})
        self.assertFalse(Loan.objects.exists(), "all or nothing")
        page = self.client.post(f"{at}/do/take", data, follow=True)
        self.assertContains(page, "Undo")
        self.assertEqual((Loan.objects.count(), self.stock(counted)), (3, 3))
        self.client.post(f"{at}/do/undo")
        self.assertEqual((Loan.objects.open().count(), self.stock(counted), self.stock(pieces[0])), (0, 5, 1))
        self.assertContains(self.client.post(f"{at}/do/undo", follow=True), "be undone any more")
        self.assertEqual(self.stock(counted), 5)

    def test_undo_is_only_for_the_one_who_took_it(self):
        self.make_pieces(1, location=self.box)
        self.sign_in(self.standard)
        self.client.post(f"/b/{self.box.pk}/do/take", {"pick": [Item.objects.get().pk], **MINE})
        client = self.sign_in(self.other(), self.client_class())
        client.post(f"/b/{self.box.pk}/do/undo")
        self.assertTrue(Loan.objects.open().exists())

    def test_low_stock_counts_what_is_here(self):
        item = self.make_item(quantity=3, low_stock_at=2)
        self.assertFalse(find_models(stock="low").exists())
        services.take(self.me, item, self.shelf, 2, holder=self.standard, reason="Repair")
        self.assertTrue(find_models(stock="low").exists())


class PuttingBack(WhoHasWhat):
    def test_a_part_to_another_place(self):
        item = self.make_item(quantity=5)
        loan = services.take(self.me, item, self.shelf, 4, holder=self.standard, reason="Repair")
        since = loan.lent_at
        self.sign_in(self.standard)
        address = f"/loans/{loan.pk}/return/"
        self.assertContains(self.client.get(address), "Shelf A2")
        self.client.post(address, {"location": self.box.pk, "amount": 5})
        self.assertEqual(self.stock(item), 1)
        self.client.post(address, {"location": self.box.pk, "amount": 3, "next": "mine"})
        self.assertEqual({s.location: s.quantity for s in item.stock.all()}, {self.shelf: 1, self.box: 3})
        self.assertEqual(Loan.objects.open().get().quantity, 1)
        back = Loan.objects.exclude(returned_at=None).get()
        self.assertEqual((back.quantity, back.lent_at, back.ended), (3, since, "returned"))

    def test_in_a_new_place(self):
        loan = services.take(self.me, self.make_item(), self.shelf, 1, holder=self.standard, reason="Repair")
        self.sign_in(self.standard)
        address = f"/loans/{loan.pk}/return/"
        self.assertContains(self.client.post(address, {"location": "new"}), "Say which room it is.")
        self.client.post(address, {"location": "new", "new_room": "Lab", "new_spot": "Bench"})
        self.assertEqual(Location.objects.get(room="Lab").stock.get().quantity, 1)

    def test_anybody_may_put_back_what_they_find(self):
        loan = services.take(self.me, self.make_item(), self.shelf, 1, holder=self.standard, reason="Repair")
        self.sign_in(self.other())
        self.client.post(f"/loans/{loan.pk}/return/")
        self.assertFalse(Loan.objects.open().exists())
        with self.assertRaises(PermissionDenied):
            services.give_back(Actor.web(self.viewer), loan)

    def test_putting_in_what_you_took_is_not_counted_twice(self):
        item = self.make_item(quantity=5)
        services.take(self.me, item, self.shelf, 2, holder=self.standard, reason="Repair")
        services.put_in(self.me, self.box, item, 3)  # two of them came back, and one is new
        self.assertFalse(Loan.objects.open().exists())
        self.assertEqual(self.stock(item), 6)

    def test_scanning_shows_what_belongs_here(self):
        item = self.make_item(location=self.box)
        loan = services.take(self.me, item, self.box, 1, holder=self.standard, reason="Repair")
        self.sign_in(self.standard)
        self.assertContains(self.client.get(f"/b/{self.box.pk}/put"), "Catalyst 9200")
        self.client.post(f"/b/{self.box.pk}/do/put", {"loan": loan.pk, "amount": 1})
        self.assertFalse(Loan.objects.open().exists())


class PassingOn(WhoHasWhat):
    def test_to_a_colleague(self):
        piece, friend = self.make_pieces(1)[0], self.other()
        loan = services.take(self.me, piece, self.shelf, 1, holder=self.standard, reason="Repair")
        self.sign_in(self.standard)
        self.client.post(f"/loans/{loan.pk}/pass/", {"user": friend.pk, "back": "yes", "why": "Repair"})
        new = Loan.objects.open().get()
        self.assertEqual((new.holder, new.source, Loan.objects.get(pk=loan.pk).ended), (friend, self.shelf, "passed"))
        self.assertEqual(self.stock(piece), 0)
        third = self.sign_in(self.other("third"), self.client_class())
        self.assertEqual(third.post(f"/loans/{new.pk}/pass/", GIVE).status_code, 403)
        self.assertTrue(AuditEvent.objects.filter(action="item.passed").exists())

    def test_i_have_it_now(self):
        piece, friend = self.make_pieces(1)[0], self.other()
        services.take(self.me, piece, self.shelf, 1, holder=self.standard, reason="Repair")
        client = self.sign_in(friend)
        self.assertContains(client.get(f"/items/{piece.pk}/"), "I have it now")
        client.post(f"/items/{piece.pk}/take-over/")
        self.assertEqual(Loan.objects.open().get().holder, friend)
        self.assertNotContains(client.get(f"/items/{piece.pk}/"), "I have it now")
        client.post(f"/items/{piece.pk}/take-over/")  # pressing twice changes nothing
        self.assertEqual(Loan.objects.count(), 2)

    def test_closing_keeps_the_history(self):
        piece = self.make_pieces(1)[0]
        loan = services.take(self.me, piece, self.shelf, 1, person="Khalid", reason="Repair", for_good=True)
        with self.assertRaises(PermissionDenied):
            services.close_entry(self.me, loan)
        self.sign_in(self.manager)
        self.client.post(f"/loans/{loan.pk}/close/", {"next": "given"})
        piece.refresh_from_db()
        loan.refresh_from_db()
        self.assertEqual((piece.is_archived, loan.ended, loan.returned_by), (True, "closed", self.manager))
        self.assertIn("item.closed", AuditEvent.objects.values_list("action", flat=True))


class Names(WhoHasWhat):
    """“Used by someone”, wherever the names could show."""

    def setUp(self):
        super().setUp()
        self.friend = self.other()
        self.piece, self.lent = self.make_pieces(2)
        services.take(Actor.web(self.friend), self.piece, self.shelf, 1, holder=self.friend, reason="Secret project")
        services.take(self.boss, self.lent, self.shelf, 1, person="Khalid Harbi", reason="Secret project",
                      due=timezone.localdate())
        self.pages = ["/", "/loans/", "/mine/", "/items/", "/items/?view=pieces", "/items/?stock=lent", "/items/?q=Khalid",
                      "/items/?q=Noura", f"/models/{self.piece.product_id}/", f"/items/{self.piece.pk}/",
                      f"/items/{self.lent.pk}/", f"/b/{self.shelf.pk}", f"/b/{self.shelf.pk}/put",
                      f"/b/{self.shelf.pk}/put?q=Forti", f"/b/{self.shelf.pk}/take", f"/items/{self.lent.pk}/delete/",
                      f"/models/{self.piece.product_id}/delete/", f"/loans/{Loan.objects.first().pk}/return/",
                      f"/loans/{Loan.objects.last().pk}/return/"]
        Loan.objects.update(lent_at=timezone.now() - timedelta(days=40))

    def test_hidden_from_everybody_else(self):
        for user in (self.standard, self.viewer):
            client = self.sign_in(user, self.client_class())
            for path in self.pages:
                page = client.get(path, follow=True).content.decode()
                for word in ("Noura", "Secret project", "value=\"colleague") if "q=" not in path else ("Secret project",):
                    self.assertNotIn(word, page, f"{user} {path}")
                if "q=" not in path:
                    self.assertNotIn("Khalid", page, f"{user} {path}")
            self.assertContains(client.get("/loans/"), "someone")
            self.assertContains(client.get(f"/items/{self.piece.pk}/"), "someone")

    def test_a_search_for_a_name_gives_nothing_away(self):
        self.sign_in(self.standard)
        for name in ("Khalid", "Noura", "Secret"):
            self.assertContains(self.client.get(f"/items/?q={name}"), "Nothing matches")

    def test_messages_hide_them_too(self):
        for call in (lambda: services.delete_item(self.me, self.lent),
                     lambda: services.set_item_archived(self.me, self.lent, True)):
            with self.assertRaisesMessage(ValidationError, "Someone still has"):
                call()

    def test_shown_to_those_who_should_know_and_to_the_person(self):
        self.sign_in(self.manager)
        page = self.client.get("/loans/")
        self.assertContains(page, "Khalid Harbi")
        self.assertContains(page, "Noura Saleh")
        self.assertContains(page, "Secret project")
        client = self.sign_in(self.friend, self.client_class())
        self.assertContains(client.get(f"/items/{self.piece.pk}/"), "Secret project")
        self.assertNotContains(client.get("/loans/"), "Khalid")

    def test_ordinary_report(self):
        for user, seen in ((self.standard, False), (self.manager, True)):
            client = self.sign_in(user, self.client_class())
            client.post("/items/pick/", {"item": [self.piece.pk, self.lent.pk], "then": "report"})
            client.get("/report/")
            client.post("/report/", {"title": "R", "group_by": "none", "layout": "table", "details": ["quantity", "loans"],
                                     "orientation": "portrait"})
            text = last_pdf()
            self.assertEqual(("Khalid" in text, "someone" in text), (seen, not seen), text)
            self.assertNotIn("Secret", text)

    def test_report_on_who_has_what(self):
        address = reverse("holders_report")
        self.sign_in(self.standard)
        self.assertEqual(self.client.get(address).status_code, 403)
        self.client.logout()
        self.sign_in(self.manager)
        for group in ("person", "category", "none"):
            page = self.client.post(address, {"title": "Who", "show": "use", "group_by": group, "signature": "on"})
            self.assertEqual(page.status_code, 200)
            text = last_pdf()
            for word in ("Khalid Harbi", "Noura Saleh", "Secret project", "FortiGate 40F", "2 entries", "Signature"):
                self.assertIn(word, text)
        self.assertEqual(AuditEvent.objects.first().action, "report.created")
        self.assertContains(self.client.get(address + "?show=given"), "nothing to report")
        client = self.sign_in(self.admin, self.client_class())  # a document is only for the one who made it
        self.assertEqual(client.get(f"/documents/{Document.objects.latest('created_at').pk}/").status_code, 404)

    def test_view_permission_alone(self):
        accounts.update_user(CLI, self.viewer, extra=["holders.view"])
        self.sign_in(self.viewer)
        page = self.client.get("/loans/")
        self.assertContains(page, "Khalid Harbi")
        self.assertNotContains(page, "/close/")
        self.assertEqual(self.client.get(reverse("holders_report")).status_code, 200)


class Owned(WhoHasWhat):
    def mine(self, name="My laptop", **values):
        return services.create_item(self.me, name=name, category=self.category, stock=[(self.shelf, 1)],
                                    owner=self.standard, **values)

    def test_registering_your_own(self):
        self.sign_in(self.standard)
        self.assertContains(self.client.get(f"/items/new/?mine=1&category={self.category.pk}&name=Bag&start=1"),
                            "Owned by")
        item = self.mine()
        self.assertEqual((item.owner_name, Product.objects.with_totals().get().total), (self.standard.display_name, 0))
        page = self.client.get("/mine/")
        self.assertContains(page, "My laptop")
        self.assertContains(self.client.get("/items/"), "Personal")
        item = services.update_item(self.me, item, notes="Mine")
        services.take(self.me, item, self.shelf, 1, holder=self.standard)  # and nobody asks why
        self.assertFalse(Loan.objects.exists())
        services.delete_item(self.me, item)
        self.assertFalse(Item.objects.exists())

    def test_managers_find_what_belongs_to_others(self):
        self.mine()
        services.create_item(CLI, name="Drill", category=self.category, stock=[(self.shelf, 1)], owner_name="Khalid")
        kept = self.make_item("Company switch", quantity=1)
        taken = self.mine("My tablet")
        services.take(self.me, taken, self.shelf, 1, holder=self.standard)
        for user in (self.manager, self.admin):
            client = self.sign_in(user, self.client_class())
            self.assertContains(client.get("/mine/"), "Everybody's personal things (3)")
            self.assertContains(client.get("/loans/"), "Personal things (3)")
            page = client.get("/mine/everybody/")
            for word in ("My laptop", "My tablet", "With its owner", "Drill", "Khalid", "no account",
                         self.standard.display_name):
                self.assertContains(page, word)
            self.assertNotContains(page, kept.name)
        self.assertContains(client.get(f"/manage/users/{self.standard.pk}/"), f"/mine/everybody/#person-{self.standard.pk}")
        for user in (self.standard, self.viewer):
            client = self.sign_in(user, self.client_class())
            self.assertEqual(client.get("/mine/everybody/").status_code, 403)
            for address in ("/mine/", "/loans/"):
                self.assertNotContains(client.get(address), "/mine/everybody/")

    def post_new(self, **values):
        return self.client.post("/items/new/", {
            "category": self.category.pk, "name": "Bag", "owned": "me", "kept": "owner", "stock-TOTAL_FORMS": 1,
            "stock-INITIAL_FORMS": 0, **values}, follow=True)

    def test_adding_your_own_needs_no_place(self):
        self.sign_in(self.standard)
        page = self.post_new()
        item = Item.objects.get()
        self.assertTrue(item.with_owner and item.is_piece and not item.stock.exists())
        self.assertRedirects(page, f"/items/{item.pk}/")  # where its label is
        self.assertContains(page, f"/labels/?item={item.pk}&amp;owner=1")
        self.assertNotContains(page, "Not in stock")
        self.assertContains(self.client.get("/mine/"), "With its owner")
        self.assertContains(self.client.get("/items/"), "Bag")
        self.assertEqual(self.client.get("/items/?stock=out").context["page"].paginator.count, 0)
        self.assertContains(self.post_new(name="Company bag", owned="company"), "Choose where they are.")
        self.assertContains(self.post_new(name="My bag", kept="place"), "Choose where they are.")
        self.assertEqual(Item.objects.count(), 1)
        self.post_new(name="Shelved bag", kept="place", **{"stock-0-location": self.shelf.pk, "stock-0-quantity": 1})
        self.assertEqual(self.stock(Item.objects.get(product__name="Shelved bag")), 1)
        with self.assertRaises(ValidationError):
            services.add_items(self.me, item.product, with_owner=True)

    def test_things_that_are_only_counted_or_labelled(self):
        for name, tracking in (("Own cable", "counted"), ("Own glue", "label")):
            kind = self.counted() if tracking == "counted" else self.category
            product = services.create_product(CLI, name=name, category=kind)
            Product.objects.filter(pk=product.pk).update(tracking=tracking)
            product.refresh_from_db()
            item, = services.add_items(self.me, product, with_owner=True, owner=self.standard)
            self.assertTrue(Item.objects.get(pk=item.pk).with_owner)
            for user in (self.standard, self.admin, self.viewer):
                client = self.sign_in(user, self.client_class())
                self.assertContains(client.get(f"/items/{item.pk}/"), self.standard.display_name)
                self.assertEqual(client.get(f"/items/?q={name}").status_code, 200)

    def test_owners_neither_take_nor_put_back(self):
        item = self.mine()
        self.sign_in(self.standard)
        self.assertContains(self.client.get(f"/items/{item.pk}/"), "I have it with me")
        self.client.post(f"/items/{item.pk}/take/", {"keep": 1, "location": self.shelf.pk})
        self.assertFalse(Loan.objects.exists())
        self.assertEqual(self.stock(item), 0)
        self.assertFalse(self.client.get("/loans/").context["loans"])
        self.assertContains(self.client.get("/mine/"), "You have nothing to put back.")
        services.put_in(self.me, self.shelf, item, 1)
        self.assertContains(self.client.get(reverse("place_action", args=[self.shelf.pk, "take"])), "Your own things")
        self.client.post(reverse("place_take", args=[self.shelf.pk]), {"item": item.pk, "amount": 1})
        self.assertEqual((self.stock(item), Loan.objects.count()), (0, 0))
        self.client.post(reverse("place_undo", args=[self.shelf.pk]))
        self.assertEqual(self.stock(item), 1)

    def test_from_the_owner_to_a_colleague_and_back(self):
        item, _ = services.add_items(self.me, self.make_pieces(1)[0].product, with_owner=True, serials=["A", "B"],
                                     owner=self.standard)
        colleague = self.other()
        self.sign_in(self.standard)
        address = f"/items/{item.pk}/take/"
        self.assertContains(self.client.get(address), "to somebody")
        self.client.post(address, {"user": colleague.pk, "why": "Repair", "back": "yes", "amount": 1})
        loan = Loan.objects.get()
        self.assertEqual((loan.holder, loan.source), (colleague, None))
        self.assertFalse(Item.objects.get(pk=item.pk).with_owner)
        self.assertContains(self.client.get("/mine/"), "I have it back")
        for user in (self.admin, colleague):
            client = self.sign_in(user, self.client_class())
            for page in ("/loans/", "/mine/", f"/items/{item.pk}/", f"/loans/{loan.pk}/return/",
                         reverse("place_action", args=[self.shelf.pk, "put"])):
                self.assertEqual(client.get(page).status_code, 200, page)
        self.client.logout()
        self.assertEqual(self.client.get(f"/i/{item.pk}-{item.code}").status_code, 200)
        self.sign_in(self.manager)
        self.client.post(reverse("holders_report"), {"title": "Who", "show": "use", "group_by": "person"})
        self.assertIn(f"With {self.standard.display_name}", last_pdf())
        client = self.sign_in(colleague, self.client_class())
        client.post(f"/loans/{loan.pk}/return/")  # it has no place, so it goes back to its owner
        self.assertFalse(Loan.objects.open().exists())
        self.assertTrue(Item.objects.get(pk=item.pk).with_owner)

    def test_borrowed_from_the_shelf_and_given_to_the_owner(self):
        item, colleague = self.mine(), self.other()
        for back in (lambda loan: services.back_to_owner(Actor.web(colleague), loan),
                     lambda loan: services.pass_on(Actor.web(colleague), loan, holder=self.standard)):
            services.put_in(self.me, self.shelf, item, 1)
            services.take(self.boss, item, self.shelf, 1, holder=colleague, reason="Repair")
            back(Loan.objects.open().get())
            self.assertTrue(Item.objects.get(pk=item.pk).with_owner)
        company = self.make_item(quantity=1)
        services.take(self.me, company, self.shelf, 1, holder=self.standard, reason="Repair")
        with self.assertRaises(ValidationError):
            services.back_to_owner(self.me, Loan.objects.open().get())
        services.set_owner(self.boss, company, self.standard)  # it was theirs all along
        self.assertFalse(Loan.objects.open().exists())

    def test_an_administrator_corrects_what_somebody_registered(self):
        self.sign_in(self.standard)
        self.post_new()
        item = Item.objects.get()
        client = self.sign_in(self.admin, self.client_class())
        self.assertContains(client.get("/mine/everybody/"), f"/items/{item.pk}/edit/")
        page = client.get(f"/items/{item.pk}/edit/")
        data = {k: "" if v is None else v for k, v in page.context["form"].initial.items()
                if v is not False and isinstance(v, (str, int, type(None)))}
        page = client.post(f"/items/{item.pk}/edit/", {
            **data, "category": self.category.pk, "name": "Laptop bag", "serial_number": "X1",
            "stock-TOTAL_FORMS": 1, "stock-INITIAL_FORMS": 0}, follow=True)
        self.assertContains(page, "Item saved.")
        item = Item.objects.get()
        self.assertEqual((item.product.name, item.serial_number, item.owner), ("Laptop bag", "X1", self.standard))
        self.assertTrue(item.with_owner)
        services.set_item_archived(self.me, item, True)
        self.assertContains(client.get("/mine/everybody/"), "1 archived")

    def test_older_entries_of_owners_are_closed(self):
        item, drill = self.mine(), services.create_item(CLI, name="Drill", category=self.category, owner_name="Khalid")
        lent = self.make_item("Company switch", quantity=1)
        for thing, holder, person in ((item, self.standard, "x"), (drill, None, "khalid"), (lent, self.standard, "x")):
            Loan.objects.create(item=thing, quantity=1, person=person, holder=holder, source=self.shelf)
        self.assertEqual(end_own_loans(Loan), 2)
        self.assertEqual(Loan.objects.open().get().item, lent)

    def test_found_by_a_new_name(self):
        item = self.mine()
        accounts.update_user(CLI, self.standard, full_name="Sara Lund")
        self.assertEqual([i.pk for i in find_items(text="lund")], [item.pk])

    def test_a_model_with_only_personal_things_is_not_missing(self):
        item = self.mine()
        self.sign_in(self.standard)
        page = self.client.get(f"/models/{item.product_id}/")
        self.assertNotContains(page, item.product.none_text, html=True)
        self.assertNotIn("big-count", page.content.decode())
        self.assertContains(page, "1 of these is personal")

    def test_nobody_claims_what_is_registered(self):
        item = self.make_item()
        with self.assertRaises(PermissionDenied):
            services.set_owner(self.me, item, self.standard)
        self.sign_in(self.standard)
        page = self.client.get(f"/items/{item.pk}/edit/")
        self.assertNotContains(page, "Owned by")
        data = {k: v for k, v in page.context["form"].initial.items() if isinstance(v, (str, int)) and v is not False}
        self.client.post(f"/items/{item.pk}/edit/", {**data, "owned": "me", "location_0": self.shelf.pk, "quantity_0": 5})
        item.refresh_from_db()
        self.assertFalse(item.is_personal)
        services.set_owner(self.boss, item, self.standard)
        services.set_owner(self.boss, item, None, "Khalid")
        services.set_owner(self.boss, item)
        self.assertEqual(AuditEvent.objects.filter(action="item.owner").count(), 3)

    def test_only_the_owner_and_managers_touch_it(self):
        item, other = self.mine(), Actor.web(self.other())
        for call in (lambda: services.take(other, item, self.shelf, 1, holder=other.user, reason="Repair"),
                     lambda: services.update_item(other, item, notes="Hm"), lambda: services.delete_item(other, item),
                     lambda: services.set_item_archived(other, item, True),
                     lambda: services.adjust_stock(other, item, self.shelf, -1),
                     lambda: services.move_stock(other, item, self.shelf, self.box, 1),
                     lambda: services.change_groups(other, [item], add=[self.group]),
                     lambda: services.delete_product(other, item.product),
                     lambda: services.update_product(other, item.product, name="Hm")):
            with self.assertRaisesMessage(ValidationError, "belongs to"):
                call()
        self.sign_in(other.user)
        self.assertNotContains(self.client.get(f"/items/{item.pk}/"), "/take/")
        services.take(self.boss, item, self.shelf, 1, person="Khalid", reason="Repair")
        services.give_back(other, Loan.objects.get())  # bringing it back is always welcome

    def test_a_counted_thing_of_somebody_is_followed_too(self):
        drill = services.create_item(CLI, name="Drill", category=self.counted(), stock=[(self.shelf, 1)], owner_name="Khalid")
        with self.assertRaises(ValidationError):
            services.take_out(self.boss, self.shelf, drill, 1)

    def test_same_model_as_the_company_has(self):
        self.make_pieces(2)
        item = self.mine("FortiGate 40F")
        product = Product.objects.with_totals().get()
        self.assertEqual((item.product, product.total), (product, 2))
        self.sign_in(self.standard)
        self.assertContains(self.client.get(f"/models/{product.pk}/"), "Personal")

    def test_label_names_the_owner(self):
        item = self.mine()
        self.sign_in(self.standard)
        page = self.client.get(f"/labels/?item={item.pk}&owner=1", follow=True)
        self.assertEqual(page.status_code, 200)
        self.assertIn("owner", self.client.session["label_options"]["show"])
        self.assertIn("Belongs to", last_pdf())

    def test_not_for_everybody_with_a_phone(self):
        self.mine()
        services.save_entry(CLI, Location, self.shelf, room="Store", spot="Shelf A2")
        self.shelf.refresh_from_db()
        self.assertNotContains(self.client.get(f"/b/{self.shelf.pk}-{self.shelf.code}"), "My laptop")

    def test_what_somebody_leaves_behind(self):
        self.mine()
        services.take(self.me, self.make_item(), self.shelf, 1, holder=self.standard, reason="Repair")
        self.sign_in(self.admin)
        page = self.client.get(f"/manage/users/{self.standard.pk}/")
        self.assertContains(page, "1 thing to put back")
        self.assertContains(page, "Catalyst 9200")
        self.assertContains(page, "1 personal thing is registered")

    def test_csv(self):
        self.mine(notes="x")
        self.make_item("My laptop", category=self.category, quantity=2, piece=False)
        buffer = io.StringIO()
        export_csv(self.boss, buffer)
        text = buffer.getvalue()
        self.assertIn("standard", text)
        before = list(Item.objects.order_by("pk").values_list("owner", "owner_name"))
        import_csv(self.boss, text)
        self.assertEqual(list(Item.objects.order_by("pk").values_list("owner", "owner_name")), before)
        rows = "name,category,quantity,room,owner\nCamera,Switches,1,Store,standard\nCamera,Switches,1,Store,Khalid\n"
        import_csv(self.boss, rows, create_missing=True)
        self.assertEqual(set(Item.objects.filter(product__name="Camera").values_list("owner", "owner_name")),
                         {(self.standard.pk, self.standard.display_name), (None, "Khalid")})


class Upgrade(WhoHasWhat):
    def test_roles(self):
        roles = {slug: Role.objects.get(slug=slug) for slug in ("inventory-manager", "standard-user", "view-only")}
        auditor = accounts.save_role(CLI, name="Auditor", capabilities=["audit.view"])
        for role in roles.values():
            role.capabilities.remove(*role.capabilities.filter(code__startswith="holders."))
        import_module("accounts.migrations.0004_who_has_what").grant(apps, None)
        found = {name: {c for c in Role.objects.get(pk=role.pk).codes if c.startswith("holders.")}
                 for name, role in {**roles, "auditor": auditor}.items()}
        self.assertEqual(found, {"inventory-manager": {"holders.view", "holders.manage"}, "standard-user": set(),
                                 "view-only": set(), "auditor": {"holders.view"}})

    def test_an_older_loan_still_works(self):
        item = self.make_item(quantity=3)
        Stock.objects.update(quantity=2)
        loan = Loan.objects.create(item=item, quantity=1, person="Khalid", source=self.shelf)
        self.sign_in(self.manager)
        self.assertContains(self.client.get("/loans/"), "Khalid")
        self.client.post(f"/loans/{loan.pk}/return/")
        self.assertEqual(self.stock(item), 3)
