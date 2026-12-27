import io
import json
import zipfile

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from audit.models import AuditEvent
from core import archives
from core.actor import Actor
from inventory import packs, services
from inventory.icons import CATEGORY_ICONS
from inventory.models import COLOURS, Category, Group, Location, Logo, Pack, Product, Template

from .helpers import CLI, AppTestCase


def picture(colour="red", size=(60, 30), form="PNG"):
    out = io.BytesIO()
    Image.new("RGB", size, colour).save(out, form)
    return out.getvalue()


def pack_data(**changes):
    return {"format": packs.FORMAT, "format_version": 1, "id": "lab", "name": "Lab", "categories": [
        {"name": "Glassware", "icon": "flask-conical", "colour": "sky"}], **changes}


def zipped(data, files=(), folder=""):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(f"{folder}pack.json", json.dumps(data))
        for name, content in dict(files).items():
            archive.writestr(folder + name, content)
    return SimpleUploadedFile("lab.zip", out.getvalue())


WITH_LOGO = {"logos": [{"id": "beaker", "name": "Beaker", "picture": "pictures/beaker.png"}],
             "categories": [{"name": "Glassware", "logo": "beaker", "icon": "flask-conical"}]}


class Reading(AppTestCase):
    def problems(self, data):
        with self.assertRaises(packs.PackError) as caught:
            packs.read_json(data if isinstance(data, (str, bytes)) else json.dumps(data))
        return " ".join(caught.exception.messages)

    def test_everything_wrong_is_named_with_its_place(self):
        found = self.problems(pack_data(id="Not good", surprise=1, categories=[
            {"name": "A", "icon": "nope", "colour": "gold", "tracking": "piece", "logo": "x"},
            {"name": "a", "fields": {"serial_number": "must", "size": "ask"}, "details": [{"label": ""}, 5]}],
            models=[{"name": "X", "category": "A", "low_stock_at": "3"}], locations=[{"room": "R", "kind": "box"}], groups={}))
        for part in ("id: can only", "“surprise” isn't known here", "categories 1.icon", "categories 1.colour: “gold”",
                     "categories 1.tracking: “piece” isn't one of: pieces, counted", "categories 1.logo",
                     "“a” is in the list twice",
                     "categories 2.fields: “size”", "Counted things have no serial numbers", "categories 2.details 1.label",
                     "categories 2.details 2: must be an object", "models 1.name", "models 1.low_stock_at",
                     "locations 1: a box",
                     "groups: must be a list"):
            self.assertIn(part, found)

    def test_files_that_are_not_packs(self):
        for text, part in (("[]", "not a pack"), ("{", "Line 1, character 2"), (b"\xff\xfe\x00", "UTF-8"),
                           ("[" * 100_000, "JSON"), ('{"n": ' + "9" * 5000 + "}", "JSON"), ('{"id": 1, "id": 2}', "twice"),
                           (json.dumps(pack_data(format_version=3)), "reads 1 and 2"),
                           (json.dumps(pack_data(categories=[])), "nothing"),
                           (json.dumps(pack_data(name="a\u0000b")), "invisible")):
            self.assertIn(part, self.problems(text), text[:20])

    def test_zip(self):
        for folder in ("", "my lab/"):
            content, pictures = packs.read_file(zipped(pack_data(**WITH_LOGO), {"pictures/beaker.png": picture()}, folder))
            self.assertEqual(Image.open(pictures["beaker"]).size, (320, 320))
        cases = [(zipped(pack_data(**WITH_LOGO)), "isn't in the zip"),
                 (zipped(pack_data(**WITH_LOGO), {"pictures/beaker.png": b"<svg onload='x'/>"}), "SVG"),
                 (zipped(pack_data(**WITH_LOGO), {"pictures/beaker.png": b"0" * 6_000_000}), "too large"),
                 (SimpleUploadedFile("x.zip", b"PK\x03\x04broken"), "damaged"),
                 (SimpleUploadedFile("x.json", json.dumps(pack_data(**WITH_LOGO)).encode()), "one zip file")]
        for upload, part in cases:
            with self.assertRaises(packs.PackError) as caught:
                packs.read_file(upload)
            self.assertIn(part, " ".join(caught.exception.messages))

    def test_the_ready_ones_work_together(self):
        self.assertGreaterEqual(len(packs.built_in()), 8)
        for content in packs.built_in().values():
            rows = packs.plan(CLI, content)
            self.assertFalse([e for e in rows["models"] if e["missing"]], content["id"])
            done = packs.take_over(CLI, content, None, [e["key"] for part in rows.values() for e in part])
            self.assertGreater(done["models"] + done["categories"], 5)
            self.assertEqual(packs.count_new(packs.plan(CLI, content)), 0, content["id"])


class Using(AppTestCase):
    def add(self, data=None, files=None, user=None):
        content, pictures = packs.read_file(zipped(data or pack_data(**WITH_LOGO), files or {"pictures/beaker.png": picture()}))
        return packs.store(Actor.web(user or self.standard), content, pictures)

    def test_add_choose_and_update(self):
        self.sign_in(self.standard)
        data = pack_data(groups=[{"name": "Teaching"}], locations=[{"room": "Lab", "cabinet": "Cabinet 1", "kind": "cabinet"}],
                         models=[{"name": "Beaker", "category": "Glassware"}, {"name": "Tube", "category": "Glassware"}])
        page = self.client.post("/manage/packs/add/", {"text": json.dumps(data)}, follow=True)
        self.assertContains(page, "Nothing in your inventory has changed yet")
        self.assertFalse(Category.objects.filter(name="Glassware").exists())
        page = self.client.post("/manage/pack/lab/", {"take": ["model-0", "location-0"]}, follow=True)
        self.assertContains(page, "Added 1 category, 1 location, 1 item.")  # the model brings its category along
        self.assertEqual(Product.objects.get(category__name="Glassware").name, "Beaker")
        self.assertEqual(Location.objects.get(room="Lab").spot, "Cabinet 1")
        self.assertFalse(Group.objects.filter(name="Teaching").exists())
        self.assertContains(self.client.post("/manage/pack/lab/", follow=True), "Nothing was ticked, so nothing was added.")
        # The newer list only brings what is new, and leaves changes alone.
        Category.objects.filter(name="Glassware").update(colour="pink")
        data["models"].append({"name": "Funnel", "category": "Glassware"})
        self.client.post("/manage/packs/add/", {"file": SimpleUploadedFile("lab.json", json.dumps(data).encode())})
        page = self.client.get("/manage/pack/lab/")
        self.assertContains(page, "Funnel")
        self.client.post("/manage/pack/lab/", {"take": [f"model-{n}" for n in range(3)] + ["category-0"]})
        self.assertEqual(Product.objects.filter(category__name="Glassware").count(), 3)
        self.assertEqual(Category.objects.get(name="Glassware").colour, "pink")
        self.assertEqual(Pack.objects.count(), 1)
        self.assertEqual(AuditEvent.objects.filter(action__startswith="pack.").count(), 4)

    def test_logos_follow_the_newer_version(self):
        pack = self.add()
        packs.take_over(CLI, pack.content, pack, ["category-0"])
        category, first = Category.objects.get(name="Glassware"), Logo.objects.get()
        self.assertEqual(category.logo, first)
        self.sign_in(self.standard)
        self.assertContains(self.client.get("/manage/categories/"), f"/logos/{first.pk}/")
        self.assertEqual(self.client.get(f"/logos/{first.pk}/").headers["Content-Type"], "image/png")
        self.add()
        self.assertEqual(Logo.objects.get(), first)
        with self.captureOnCommitCallbacks(execute=True):
            self.add(files={"pictures/beaker.png": picture("blue")})
        category.refresh_from_db()
        self.assertEqual(category.logo, Logo.objects.get())
        self.assertNotEqual(category.logo, first)
        self.assertFalse(first.image.storage.exists(first.image.name))
        self.add(pack_data())  # the logo is gone from the pack, but still in use
        self.assertEqual(Logo.objects.count(), 1)
        packs.remove(CLI, Pack.objects.get())
        category.refresh_from_db()
        self.assertEqual((category.logo, category.icon), (None, "flask-conical"))

    def test_looks_for_a_category_that_is_already_here(self):
        content = packs.check(pack_data(categories=[{"name": "switches", "icon": "router", "colour": "teal"}]))
        entry = packs.plan(CLI, content)["categories"][0]
        packs.take_over(CLI, content, None, [entry["key"]])
        self.category.refresh_from_db()
        self.assertEqual(self.category.colour, "blue")
        packs.take_over(CLI, content, None, [entry["looks_key"]])
        self.category.refresh_from_db()
        self.assertEqual((self.category.name, self.category.icon, self.category.colour), ("Switches", "router", "teal"))

    def test_loose_pictures_become_a_set(self):
        self.sign_in(self.standard)
        files = [SimpleUploadedFile("lab_coat.png", picture()), SimpleUploadedFile("نظارة.jpg", picture(form="JPEG"))]
        page = self.client.post("/manage/packs/logos/", {"name": "شعارات", "pictures": files}, follow=True)
        self.assertContains(page, "Lab coat")
        self.assertContains(page, "نظارة")
        self.client.post("/manage/packs/logos/", {"name": "شعارات", "pictures": [SimpleUploadedFile("Pen.png", picture())]})
        self.assertEqual((Pack.objects.count(), Logo.objects.count()), (1, 3))
        page = self.client.post("/manage/packs/logos/", {"name": "x", "pictures": [SimpleUploadedFile("a.svg", b"<svg/>")]})
        self.assertContains(page, "SVG isn&#x27;t accepted")
        logo = Logo.objects.get(name="Pen")
        data = {"name": "Pens", "tracking": "counted", "icon": f"logo:{logo.pk}", "colour": "blue", "serial_numbers": "hidden",
                **{f"need_{name}": "optional" for name in ("description", "manufacturer", "model_number", "part_number")},
                "own-TOTAL_FORMS": 0, "own-INITIAL_FORMS": 0}
        self.client.post("/manage/categories/new/", data)
        pens = Category.objects.get(name="Pens")
        self.assertEqual(pens.logo, logo)
        self.assertContains(self.client.get(f"/manage/categories/{pens.pk}/"), f'value="logo:{logo.pk}" checked')
        self.client.post(f"/manage/categories/{pens.pk}/", {**data, "icon": "pen"})
        pens.refresh_from_db()
        self.assertEqual((pens.logo, pens.icon), (None, "pen"))
        self.assertContains(self.client.post(f"/manage/categories/{pens.pk}/", {**data, "icon": "zzz"}), "Choose an icon")

    def test_refused_pack_comes_with_a_text_for_an_assistant(self):
        self.sign_in(self.standard)
        wrong = pack_data(categories=[{"name": "A", "icon": "zzz"}])
        page = self.client.post("/manage/packs/add/", {"text": json.dumps(wrong)})
        self.assertContains(page, "Please correct this pack", status_code=400)
        self.assertContains(page, "categories 1.icon", status_code=400)
        self.assertContains(self.client.post("/manage/packs/add/", {}), "one of the two")
        page = self.client.post("/manage/packs/add/", {"text": json.dumps(pack_data(id="university-lab"))})
        self.assertContains(page, "Choose another id", status_code=400)

    def test_a_product_line_goes_into_the_categories_that_are_here(self):
        """Models only, for a category that exists. One that was typed by hand before isn't ticked."""
        self.make_item("FortiSwitch 124F", category=self.category)
        content = packs.check(pack_data(id="line", categories=[], models=[
            {"name": name, "category": "switches", "brand": "Fortinet", "model_number": number}
            for name, number in (("FortiSwitch 124F", "FS-124F"), ("FortiSwitch 148F", "FS-148F"))]))
        packs.store(Actor.web(self.standard), content, {})
        self.sign_in(self.standard)
        page = self.client.get("/manage/pack/line/")
        self.assertContains(page, "You have one like this")
        self.assertContains(page, 'value="model-1" checked')
        self.assertNotContains(page, 'value="model-0" checked')
        self.client.post("/manage/pack/line/", {"take": ["model-1"]})
        added = Product.objects.get(name="FortiSwitch 148F")
        self.assertEqual((added.category, added.manufacturer), (self.category, "Fortinet"))
        self.assertContains(self.client.get(f"/items/new/?model={added.pk}"), "FortiSwitch 148F")

    def test_nothing_is_added_when_one_row_is_refused(self):
        content = packs.check(pack_data(categories=[{"name": "A", "fields": {"brand": "must"}}, {"name": "B"}],
                                        models=[{"name": "Thing", "category": "Switches"}]))
        services.set_entry_archived(CLI, self.category, True)
        with self.assertRaises(packs.PackError) as caught:
            packs.take_over(CLI, content, None, ["category-0", "category-1", "model-0"])
        self.assertIn("Thing:", caught.exception.messages[0])
        self.assertFalse(Category.objects.filter(name__in=["A", "B"]).exists())

    def test_share_and_add_again(self):
        self.add()
        packs.take_over(CLI, Pack.objects.get().content, Pack.objects.get(), ["category-0"])
        self.make_item("Beaker", category=Category.objects.get(name="Glassware"), description="Two\r\nlines")
        self.sign_in(self.standard)
        answer = self.client.post("/manage/packs/share/", {"name": "Our lab", "models": "on", "locations": "on"})
        content, pictures = packs.read_file(SimpleUploadedFile("our.zip", answer.content))
        self.assertEqual((content["id"], set(pictures)), ("our-lab", {"glassware"}))
        self.assertEqual([m["name"] for m in content["models"]], ["Beaker"])
        self.assertEqual(packs.count_new(packs.plan(CLI, content)), 0)
        self.assertNotIn(b"quantity", answer.content)
        for slug in ("lab", "university-lab"):
            name, data = packs.download(*packs.find(slug))
            self.assertEqual(packs.read_file(SimpleUploadedFile(name, data))[0], packs.find(slug)[0])

    def test_inventory_backup_has_the_packs(self):
        pack = self.add()
        packs.take_over(CLI, pack.content, pack, ["category-0"])
        path = archives.export_inventory(CLI)
        try:
            packs.remove(CLI, pack)
            archives.restore_inventory(CLI, path)
        finally:
            path.unlink()
        category = Category.objects.get(name="Glassware")
        self.assertEqual((category.logo.name, category.logo.pack.slug), ("Beaker", "lab"))
        self.assertTrue(packs._bytes(category.logo))


class Guides(AppTestCase):
    def test_guide_and_skill_match_the_code(self):
        root = settings.BASE_DIR.parent
        for path in ("wiki/reference/pack-format.md", "skills/inventory-packs/SKILL.md"):
            if not (root / path).exists():
                self.skipTest("The container only has the application itself")
            text = (root / path).read_text()
            packs.read_json(next(p for p in text.split("```json\n")[1:] if p.startswith("{")).split("```")[0])
            for name in CATEGORY_ICONS:
                self.assertRegex(text, rf"[ ,]{name}[,\n]")
            for word in [*packs.ASKED, *packs.MODEL_FIELDS, *packs.NEEDS, *Location.Kind.values, *(c for c, _ in COLOURS)]:
                self.assertIn(word, text)


class ByManufacturer(AppTestCase):
    """Lists of one maker: choosing from a pack, typing one, and sharing one."""

    def setUp(self):
        self.sign_in(self.manager)

    def type_list(self, products, **more):
        return self.client.post("/manage/packs/new/", {"brand": "Acme", "category": "Printers", "products": products, **more},
                                follow=True)

    def test_choosing_only_one_maker(self):
        data = pack_data(format_version=2, groups=[{"name": "Teaching"}], templates=[
            {"name": "Burner", "category": "Glassware", "details": {"brand": "acme"}}, {"name": "Anything"}], models=[
            {"name": "Flask", "category": "Glassware", "brand": "Acme"},
            {"name": "Tube", "category": "Glassware", "brand": "B & C"},
            {"name": "Beaker", "category": "Glassware"}])
        self.client.post("/manage/packs/add/", {"text": json.dumps(data)})
        page = self.client.get("/manage/pack/lab/")
        self.assertContains(page, "<bdi>acme</bdi>&nbsp;(2)")
        self.assertContains(page, "?brand=B%20%26%20C")
        page = self.client.get("/manage/pack/lab/?brand=ACME")
        for name, there in (("Flask", True), ("Burner", True), ("Tube", False), ("Beaker", False), ("Teaching", False),
                            ("Anything", False)):
            self.assertEqual(f">{name}</strong>" in page.content.decode(), there, name)
        page = self.client.get("/manage/packs/?brand=acme")
        self.assertContains(page, "/manage/pack/lab/?brand=acme")
        self.assertNotContains(page, "/manage/pack/clinic/")
        self.assertContains(self.client.get("/manage/packs/?brand=nobody"), "/manage/pack/clinic/")
        answer = self.client.post("/manage/pack/lab/?brand=acme", {"take": ["template-0", "model-0"]})
        self.assertRedirects(answer, "/manage/pack/lab/?brand=acme")
        self.assertEqual(Product.objects.get(name="Flask").category.name, "Glassware")  # it came along
        self.assertEqual(Template.objects.get(name="Burner").details["manufacturer"], "acme")
        found = self.client.get("/items/new/", {"category": Category.objects.get(name="Glassware").pk})
        self.assertContains(found, 'data-name="Burner acme"')

    def test_a_manufacturer_called_items(self):
        page = self.type_list("Label printer", brand="items")
        self.assertContains(page, "?brand=items")
        self.assertContains(self.client.get("/manage/packs/"), "?brand=items")

    def test_typing_a_list(self):
        page = self.type_list("Label printer, LP-200\n\n  Label  tape\tLT-12\nLabel tape, lt-12\nInk")
        self.assertEqual(page.redirect_chain[-1][0], "/manage/pack/acme/")
        self.assertContains(page, "Label printer")
        self.assertFalse(Product.objects.filter(manufacturer="Acme").exists())  # nothing changes until somebody chooses
        models = Pack.objects.get(slug="acme").content["models"]
        self.assertEqual([(m["name"], m["model_number"]) for m in models],
                         [("Label printer", "LP-200"), ("Label tape", "LT-12"), ("Ink", "")])
        self.type_list("Ink\nCutter", name="ACME")  # the same name adds to it
        self.assertEqual(len(Pack.objects.get(slug="acme").content["models"]), 4)
        self.client.post("/manage/pack/acme/", {"take": ["model-0"]})
        printer = Product.objects.get(name="Label printer")
        self.assertEqual((printer.manufacturer, printer.model_number, printer.category.name), ("Acme", "LP-200", "Printers"))

    def test_a_template_for_all_of_them(self):
        for template in Template.objects.all():
            with self.subTest(str(template)):
                page = self.type_list("One thing\nAnother", name=f"With {template}", template=template.pk)
                self.assertEqual(page.status_code, 200)
                pack = Pack.objects.get(name=f"With {template}")
                packs.take_over(CLI, pack.content, pack, ["model-0"])
                product = Product.objects.latest("pk")
                self.assertEqual((product.name, product.follow), ("One thing", template.setup["tracking"]))
                product.delete()

    def test_mistakes_keep_what_was_typed(self):
        page = self.client.post("/manage/packs/new/", {"category": "Printers", "products": f"X\nGood\nBad, {'1' * 121}"})
        for part in ("Line 1: the name", "Line 3: the model number", "Give the pack a name", "Good"):
            self.assertContains(page, part, status_code=400)
        page = self.client.post("/manage/packs/new/", {"category": "Printers", "products": "Good", "name": "Clinic"})
        self.assertContains(page, "comes with the application", status_code=400)
        self.assertFalse(Pack.objects.exists())

    def test_sharing_one_maker(self):
        self.type_list("Label printer")
        self.client.post("/manage/pack/acme/", {"take": ["model-0"]})
        self.counted()
        answer = self.client.post("/manage/packs/share/", {"name": "For you", "brand": "Acme", "models": "on",
                                                              "templates": "on"})
        content = json.loads(answer.content)
        self.assertEqual([[row["name"] for row in content[part]] for part in ("categories", "models")],
                         [["Printers"], ["Label printer"]])
        self.assertNotIn("templates", content)
        page = self.client.post("/manage/packs/share/", {"name": "For you", "brand": "Zzz"}, follow=True)
        self.assertContains(page, "Choose a manufacturer from the list.")
