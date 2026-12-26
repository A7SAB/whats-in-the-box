"""The editor for settings, on the page of one model and in templates, and the list of templates."""
import io
import re

from django.core.files.uploadedfile import SimpleUploadedFile
from django.http import QueryDict
from PIL import Image

from accounts.models import Capability, User
from core.actor import Actor
from inventory import setups
from inventory.models import Attribute, Product, Template
from inventory.setup_form import SetupForm, choices_as_text, choices_from_text

from .helpers import CLI, AppTestCase


def filled_in(form):
    """What a browser would send for a form that nobody touched."""
    data = QueryDict(mutable=True)
    data[f"{form.prefix}-shown"] = "1"

    def add(one, skip=()):
        for name in one.fields:
            bound = one[name]
            value = bound.value()
            if name in skip or one.fields[name].disabled or value is None or value is False:
                continue
            data[bound.html_name] = "on" if value is True else str(value)

    add(form, ("conditions", "attributes"))
    for part, rows in (("conditions", form.condition_rows), ("attributes", form.attribute_rows)):
        data.setlist(f"{form.prefix}-{part}", [str(row.number) for row in rows])
        for row in rows:
            add(row)
    return data


def picture():
    out = io.BytesIO()
    Image.new("RGB", (4, 4), "red").save(out, "PNG")
    return SimpleUploadedFile("photo.png", out.getvalue(), "image/png")


class EditorCase(AppTestCase):
    def setUp(self):
        self.actor = Actor.web(self.standard)
        self.counting = self.counted()
        self.filament = Template.objects.get(name="Filament")

    def send(self, data, setup=None, actor=None, **more):
        return SetupForm(data, setup=setup or self.filament.setup, actor=actor or self.actor, **more)

    def untouched(self, setup=None, actor=None, **more):
        return filled_in(self.send(None, setup, actor, **more))


class Editor(EditorCase):
    def test_nothing_changes_when_nothing_is_touched(self):
        for template in Template.objects.all():
            for with_locks in (False, True):
                with self.subTest(str(template), with_locks=with_locks):
                    setup = {**template.setup, "locks": ["alert"]}
                    form = self.send(self.untouched(setup, with_locks=with_locks, locks=["alert"]), setup,
                                     with_locks=with_locks, locks=["alert"])
                    self.assertTrue(form.is_valid(), form.errors)
                    self.assertEqual(form.setup, setup)

    def test_a_page_without_the_editor_changes_nothing(self):
        form = self.send(QueryDict("name=PLA"))
        self.assertTrue(form.is_valid())
        self.assertEqual(form.setup, self.filament.setup)
        self.assertFalse(form.errors)

    def test_buttons_for_rows_lose_nothing(self):
        data = self.untouched()
        data["setup-conditions-1-name"] = "Opened"
        for action, expected in [("add", ["Unused", "Opened", "Almost empty", "Do not have", None]),
                                 ("up:1", ["Opened", "Unused", "Almost empty", "Do not have"]),
                                 ("up:0", ["Unused", "Opened", "Almost empty", "Do not have"]),
                                 ("down:1", ["Unused", "Almost empty", "Opened", "Do not have"]),
                                 ("remove:0", ["Opened", "Almost empty", "Do not have"]),
                                 ("nonsense:x", ["Unused", "Opened", "Almost empty", "Do not have"])]:
            with self.subTest(action):
                data["setup-do"] = f"conditions:{action}"
                form = self.send(data)
                self.assertFalse(form.is_valid())
                self.assertFalse(form.errors)
                self.assertEqual([row["name"].value() for row in form.condition_rows], expected)
                self.assertEqual(len(form.attribute_rows), 3)

    def test_a_row_that_was_added_but_not_used_is_ignored(self):
        data = self.untouched()
        for part in ("conditions", "attributes"):
            data["setup-do"] = f"{part}:add"
            data = filled_in(self.send(data))
        form = self.send(data)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.setup, self.filament.setup)

    def test_labels_keep_their_id_and_follow_the_order_on_the_page(self):
        data = self.untouched()
        data["setup-conditions-1-name"] = "Opened"
        data.setlist("setup-conditions", ["1", "0", "3", "9"])
        data.update({"setup-conditions-9-name": "Moldy", "setup-conditions-9-meaning": "low", "setup-conditions-9-stops": "on"})
        form = self.send(data)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual([(c["id"], c["name"]) for c in form.setup["conditions"]],
                         [("used", "Opened"), ("unused", "Unused"), ("do-not-have", "Do not have"), ("moldy", "Moldy")])
        self.assertTrue(form.setup["conditions"][3]["stops"])

    def test_an_empty_new_row_is_ignored_and_a_half_one_is_not(self):
        data = self.untouched()
        data.appendlist("setup-conditions", "7")
        data.update({"setup-conditions-7-meaning": "fine", "setup-conditions-7-counts": "on"})
        self.assertTrue(self.send(data).is_valid())
        data["setup-conditions-7-stops"] = "on"
        form = self.send(data)
        self.assertFalse(form.is_valid())
        self.assertTrue(form.condition_rows[4].errors["name"])
        self.assertTrue(form.opened()["conditions"])

    def test_wrong_input_is_shown_at_its_part(self):
        for name, value, where in [("setup-alert", "-1", "alert"), ("setup-alert", "many", "alert"),
                                   ("setup-tracking", "magic", "tracking"), ("setup-check_days", "x", "check_days"),
                                   ("setup-conditions-0-name", "Used", "conditions"),
                                   ("setup-attributes-0-label", "", "attributes"),
                                   ("setup-attributes-0-label", "Diameter", "attributes"),
                                   ("setup-attributes-2-choices", "Navy = beige", "attributes")]:
            with self.subTest(name, value=value):
                data = self.untouched()
                data[name] = value
                form = self.send(data)
                self.assertFalse(form.is_valid())
                self.assertIn(where, form.errors)

    def test_choices(self):
        found = choices_from_text("Green\n\n Navy = blue\ngreen\nCream", "colour")
        self.assertEqual(found, [{"name": "Green", "colour": "green"}, {"name": "Navy", "colour": "blue"},
                                 {"name": "Cream", "colour": ""}])
        self.assertEqual(choices_as_text(found, "colour"), "Green\nNavy = blue\nCream")
        self.assertEqual(choices_from_text("R = 5", "choice"), [{"name": "R = 5", "colour": ""}])

    def test_choosing_a_known_attribute_takes_its_kind(self):
        data = self.untouched({"check_days": 1})
        data.update({"setup-attributes": "0", "setup-attributes-0-label": "color", "setup-attributes-0-kind": "",
                     "setup-attributes-0-level": "version"})
        form = self.send(data, {"check_days": 1})
        self.assertTrue(form.is_valid(), form.errors)
        row, = form.setup["attributes"]
        self.assertEqual((row["kind"], row["choices"]), ("colour", []))  # not those of another item
        data["setup-attributes-0-kind"] = "text"  # somebody wants this one, so it stays
        form = self.send(data, {"check_days": 1})
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.setup["attributes"][0]["kind"], "text")

    def test_a_new_attribute_needs_the_permission(self):
        self.viewer.extra_capabilities.set(Capability.objects.filter(code="items.edit"))
        editor = Actor.web(User.objects.get(pk=self.viewer.pk))
        data = self.untouched()
        data["setup-attributes-1-label"] = "Smell"
        self.assertFalse(self.send(data, actor=editor).is_valid())
        self.assertTrue(self.send(data).is_valid())

    def test_locked_parts_keep_what_they_have(self):
        locks = list(setups.PARTS)
        data = self.untouched()
        data.update({"setup-tracking": "pieces", "setup-alert": "99", "setup-conditions-0-name": "Hacked",
                     "setup-check_days": "5",
                     "setup-attributes-0-label": "Hacked", "setup-batches": "on", "setup-comes_back": "yes",
                     "setup-do": ""})
        form = self.send(data, locks=locks)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.setup, {**self.filament.setup, "locks": locks})
        form = self.send(data, locks=locks, actor=Actor.web(self.manager))
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual((form.setup["alert"]["at"], form.setup["locks"]), (99, locks))


class ModelSettings(EditorCase):
    def setUp(self):
        super().setUp()
        self.product = setups.create_product(CLI, template=self.filament, name="PLA filament", category=self.counting,
                                             values={"Material": "PLA"})
        self.address = f"/models/{self.product.pk}/settings/"
        self.sign_in(self.standard)

    def data(self, user=None, **changes):
        product = Product.objects.get(pk=self.product.pk)
        data = filled_in(SetupForm(setup=setups.setup_of(product), actor=Actor.web(user or self.standard), locks=product.locks,
                                   values=setups._values(product), with_place=True, place=product.alert_place))
        data["version"] = str(product.version)
        for name, value in changes.items():
            data[f"setup-{name}"] = value
        return data

    def post(self, data):
        return self.client.post(self.address, data.urlencode(), content_type="application/x-www-form-urlencoded")

    def test_change_settings_and_values(self):
        page = self.client.get(self.address)
        self.assertContains(page, "Material")
        self.assertContains(page, 'value="PLA"')
        self.assertNotContains(page, "style=")
        self.assertRedirects(self.post(self.data(check_days="30", **{"attributes-0-value": "PETG"})),
                             f"/models/{self.product.pk}/")
        self.product.refresh_from_db()
        self.assertEqual((self.product.check_days, self.product.attribute_text), (30, "PETG"))
        self.assertEqual(len(self.product.conditions), 4)

    def test_wrong_values_are_shown_and_nothing_is_lost(self):
        for name, value, text in [("attributes-0-value", "", "Material is required."),
                                  ("alert_scope", "place", "Choose the place"),
                                  ("attributes-0-label", "Warranty until", "One of these")]:
            with self.subTest(name):
                page = self.post(self.data(check_days="77", **{name: value}))
                self.assertEqual(page.status_code, 200)
                self.assertContains(page, 'value="77"')
                if text != "One of these":
                    self.assertContains(page, text)
        self.product.refresh_from_db()
        self.assertIsNone(self.product.check_days)

    def test_the_place_of_the_alert(self):
        self.post(self.data(alert_scope="place", alert_place=str(self.shelf.pk)))
        self.product.refresh_from_db()
        self.assertEqual((self.product.alert_scope, self.product.alert_place), ("place", self.shelf))

    def test_two_people_at_the_same_time(self):
        data = self.data(check_days="30")
        setups.change_setup(CLI, self.product, {**setups.setup_of(self.product), "check_days": 5})
        self.assertContains(self.post(data), "Someone else changed this item")
        self.product.refresh_from_db()
        self.assertEqual(self.product.check_days, 5)

    def test_adding_a_row_saves_nothing(self):
        page = self.post(self.data(do="attributes:add", check_days="30"))
        self.assertContains(page, 'name="setup-attributes-3-label"')
        self.assertContains(page, "autofocus")
        self.assertNotContains(page, "field-error")
        self.product.refresh_from_db()
        self.assertIsNone(self.product.check_days)

    def test_locked_parts_say_why(self):
        Product.objects.filter(pk=self.product.pk).update(locks=["alert", "conditions"])
        page = self.client.get(self.address)
        self.assertContains(page, "Locked by the template, so", count=2)
        self.assertRegex(page.content.decode(), r'name="setup-alert"[^>]*disabled')
        self.assertNotContains(page, "conditions:add")
        self.post(self.data(alert="50", check_days="9"))
        self.product.refresh_from_db()
        self.assertEqual((self.product.low_stock_at, self.product.check_days), (1, 9))

    def test_save_as_a_template(self):
        data = self.data(check_days="30")
        data["template"] = "1"
        self.post(data)
        template = Template.objects.get(name="PLA filament")
        self.assertEqual((template.category, template.setup["check_days"]), (self.counting, 30))
        data = self.data()
        data["template"] = "1"
        self.assertRedirects(self.post(data), f"/models/{self.product.pk}/")
        self.assertEqual(Template.objects.filter(name__startswith="PLA").count(), 1)

    def test_names_are_escaped(self):
        setups.change_setup(CLI, self.product, {**setups.setup_of(self.product), "conditions": [
            {"name": "<b>x</b>", "meaning": "fine"}]})
        self.assertNotContains(self.client.get(self.address), "<b>x</b>")


class TemplatePages(EditorCase):
    def setUp(self):
        super().setUp()
        self.sign_in(self.manager)

    def data(self, template=None, **changes):
        data = filled_in(SetupForm(setup=template.setup if template else {}, actor=Actor.web(self.manager), with_locks=True))
        data.update({"name": template.name if template else "", "version": str(template.version if template else "")})
        data.update(changes)
        return data

    def post(self, address, data):
        return self.client.post(address, data.urlencode(), content_type="application/x-www-form-urlencoded")

    def test_the_list(self):
        setups.save_template(CLI, name="Zip ties", category=self.counting, setup={"tracking": "counted", "locks": ["alert"]})
        setups.create_product(CLI, template=self.filament, name="PLA", category=self.counting, values={"Material": "PLA"})
        self.assertRedirects(self.client.get("/manage/templates/"), "/manage/categories/")
        page = self.client.get("/manage/categories/")
        self.assertContains(page, "1 item made with it.")
        self.assertContains(page, "locked: low alert")
        text = page.content.decode()
        self.assertLess(text.index("Cable ties"), text.index("Zip ties"))
        self.assertLess(text.index("Zip ties"), text.index('id="every"'))
        self.assertLess(text.index('id="every"'), text.index("Filament</strong>"))
        self.assertContains(page, f'href="/manage/templates/new/?category={self.counting.pk}"')
        self.client.logout()
        self.sign_in(self.standard)
        page = self.client.get("/manage/categories/")
        self.assertNotContains(page, '/manage/templates/')
        self.assertContains(page, f'href="/items/new/?template={self.filament.pk}"')

    def test_who_only_manages_templates_finds_them(self):
        user = self.viewer
        user.role.capabilities.add(*Capability.objects.filter(code="templates.manage"))
        self.client.logout()
        self.sign_in(User.objects.get(pk=user.pk))
        page = self.client.get("/manage/", follow=True)
        self.assertEqual(page.redirect_chain[-1][0], "/manage/categories/")
        self.assertContains(page, f'href="/manage/templates/{self.filament.pk}/"')
        self.assertNotContains(page, 'href="/manage/categories/new/"')

    def test_add_one_for_a_category(self):
        page = self.client.get(f"/manage/templates/new/?category={self.counting.pk}")
        self.assertContains(page, f'<option value="{self.counting.pk}" selected>')
        for wrong in ("x", "999999", "²"):
            self.assertEqual(self.client.get("/manage/templates/new/", {"category": wrong}).status_code, 200)

    def test_add_one(self):
        self.assertEqual(self.client.get("/manage/templates/new/").status_code, 200)
        data = self.data(name="Glue", category=str(self.counting.pk), detail_manufacturer="Acme", detail_unit="tubes",
                         **{"setup-tracking": "counted", "setup-lock_alert": "locked", "setup-alert": "2",
                            "setup-attributes": "0", "setup-attributes-0-label": "Smell", "setup-attributes-0-kind": "text",
                            "setup-attributes-0-level": "item"})
        answer = self.post("/manage/templates/new/", data)
        glue = Template.objects.get(name="Glue")
        self.assertRedirects(answer, f"/manage/categories/#template-{glue.pk}")
        self.assertEqual((glue.category, glue.details, glue.setup["locks"], glue.setup["alert"]["at"]),
                         (self.counting, {"manufacturer": "Acme", "unit": "tubes"}, ["alert"], 2))
        self.assertTrue(Attribute.objects.filter(label="Smell").exists())
        self.assertContains(self.post("/manage/templates/new/", data), "There is already a template")

    def test_adding_a_row_does_not_ask_for_the_name_yet(self):
        page = self.post("/manage/templates/new/", self.data(detail_unit="tubes", **{"setup-do": "conditions:add"}))
        self.assertNotContains(page, "field-error")
        self.assertContains(page, 'value="tubes"')
        self.assertContains(page, 'name="setup-conditions-0-name"')
        self.assertContains(self.post("/manage/templates/new/", self.data()), "field-error")

    def test_editing_a_used_one_leaves_the_items_alone(self):
        product = setups.create_product(CLI, template=self.filament, name="PLA", category=self.counting,
                                        values={"Material": "PLA"})
        address = f"/manage/templates/{self.filament.pk}/"
        page = re.sub(r"\s+", " ", self.client.get(address).content.decode())
        self.assertIn("1 item was made with this template. It stays as it is. Your changes apply only to new items.", page)
        self.assertIn("Save for new items", page)
        self.assertIn("Clone instead", page)
        data = self.data(self.filament, clone="1", **{"setup-alert": "7"})
        answer = self.post(address, data)
        self.filament.refresh_from_db()
        copy = Template.objects.get(name="Filament (copy)")
        self.assertRedirects(answer, f"/manage/categories/#template-{copy.pk}")
        self.assertEqual((copy.setup["alert"]["at"], self.filament.setup["alert"]["at"]), (7, 1))
        self.post(address, self.data(self.filament, **{"setup-alert": "9"}))
        self.filament.refresh_from_db()
        product.refresh_from_db()
        self.assertEqual((self.filament.setup["alert"]["at"], product.low_stock_at), (9, 1))

    def test_a_choice_alone_is_saved_too(self):
        data = self.data(self.filament, **{"setup-attributes-2-choices": "Gold\nSilver"})
        self.post(f"/manage/templates/{self.filament.pk}/", data)
        self.filament.refresh_from_db()
        self.assertEqual([c["name"] for c in self.filament.setup["attributes"][2]["choices"]], ["Gold", "Silver"])
        self.assertEqual(self.filament.version, 2)

    def test_two_people_at_the_same_time(self):
        data = self.data(self.filament, name="Mine")
        setups.save_template(CLI, self.filament, name="Theirs")
        self.assertContains(self.post(f"/manage/templates/{self.filament.pk}/", data), "Someone else changed this template")
        self.assertFalse(Template.objects.filter(name="Mine").exists())

    def test_the_picture_goes_along(self):
        address = f"/manage/templates/{self.filament.pk}/"
        self.client.post(address, {**dict(self.data(self.filament).lists()), "photo": picture()})
        self.filament.refresh_from_db()
        self.assertTrue(self.filament.image)
        self.assertEqual(self.client.get(f"{address}picture/").status_code, 200)
        self.client.post(f"{address}action/", {"action": "clone"})
        copy = Template.objects.get(name="Filament (copy)")
        self.assertTrue(copy.image)
        self.assertNotEqual(copy.image.name, self.filament.image.name)
        paper = SimpleUploadedFile("paper.pdf", b"%PDF-1.4", "application/pdf")
        page = self.client.post(address, {**dict(self.data(self.filament).lists()), "photo": paper})
        self.assertContains(page, "Use a JPEG, PNG or WebP image.")

    def test_clone_archive_restore_and_delete(self):
        address = f"/manage/templates/{self.filament.pk}/action/"
        self.assertEqual(self.client.get(address).status_code, 405)
        copy = self.client.post(address, {"action": "clone"})
        self.assertRedirects(copy, f"/manage/templates/{Template.objects.get(name='Filament (copy)').pk}/")
        self.client.post(address, {"action": "archive"})
        self.assertTrue(Template.objects.get(pk=self.filament.pk).is_archived)
        self.client.post(address, {"action": "restore"})
        self.assertFalse(Template.objects.get(pk=self.filament.pk).is_archived)
        self.assertContains(self.client.get("/manage/categories/"), 'data-confirm="Delete the template Filament?')
        self.client.post(address, {"action": "delete"})
        self.assertFalse(Template.objects.filter(pk=self.filament.pk).exists())

    def test_only_for_who_manages_templates(self):
        self.client.logout()
        self.sign_in(self.standard)
        for address in ("", "new/", f"{self.filament.pk}/"):
            self.assertEqual(self.client.get(f"/manage/templates/{address}").status_code, 403)
        answer = self.client.post(f"/manage/templates/{self.filament.pk}/action/", {"action": "delete"})
        self.assertEqual(answer.status_code, 403)
