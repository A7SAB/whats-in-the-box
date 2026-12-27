"""Pages for packs: ready-made lists and logos that people can add, take over and share."""
from django import forms
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST, require_safe

from core.web import apply_errors, needs

from . import packs
from .forms import PICTURES
from .models import Category, Pack, Product, Template

SECTIONS = [("categories", "Categories"), ("groups", "Groups"), ("locations", "Locations"), ("templates", "Templates"),
            ("models", "Items")]


class AddPackForm(forms.Form):
    file = forms.FileField(label="Pack file", required=False, widget=forms.FileInput(
        attrs={"accept": ".json,.zip,application/json,application/zip",
               "data-max-mb": packs.MAX_BYTES // 1024 // 1024}))
    text = forms.CharField(label="Or paste the pack here", required=False, max_length=packs.MAX_JSON,
                           widget=forms.Textarea(attrs={"rows": 4, "spellcheck": "false", "dir": "ltr"}))

    def clean(self):
        data = super().clean()
        if not self.errors and bool(data.get("file")) == bool(data.get("text")):
            raise ValidationError("Choose a file or paste a pack, one of the two.")
        return data


class ManyFiles(forms.FileField):
    widget = type("ManyFilesInput", (forms.ClearableFileInput,), {"allow_multiple_selected": True})

    def clean(self, data, initial=None):
        files = data if isinstance(data, (list, tuple)) else [data]
        return [super(ManyFiles, self).clean(one, initial) for one in files]


class LogosForm(forms.Form):
    name = forms.CharField(label="Name of the set", max_length=80, initial="Our logos")
    pictures = ManyFiles(label="Pictures", widget=ManyFiles.widget(
        attrs={"accept": PICTURES, "data-max-mb": packs.MAX_PICTURE // 1024 // 1024}))


class ShareForm(forms.Form):
    name = forms.CharField(label="Name of the pack", max_length=80)
    brand = forms.ChoiceField(label="From which manufacturer?", required=False)
    models = forms.BooleanField(label="Items, without how many there are", required=False, initial=True)
    templates = forms.BooleanField(label="Templates", required=False, initial=True)
    groups = forms.BooleanField(label="Groups", required=False)
    locations = forms.BooleanField(label="Locations", required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["brand"].choices = [("", "All of them"), *((name, name) for name in _brands_here())]
        self.fields["brand"].must = True


class ListForm(forms.Form):
    """A pack from a typed list, for who has no pack file and doesn't want to write one."""

    brand = forms.CharField(label="Manufacturer", max_length=120, required=False, widget=forms.TextInput(
        attrs={"list": "known-brands", "autocomplete": "off"}))
    category = forms.CharField(label="Category", max_length=80, widget=forms.TextInput(
        attrs={"list": "known-categories", "autocomplete": "off"}))
    template = forms.ModelChoiceField(Template.objects.none(), label="Template", required=False, empty_label="None")
    products = forms.CharField(label="Items", max_length=100_000, widget=forms.Textarea(
        attrs={"rows": 10, "spellcheck": "false", "placeholder": "Label printer, LP-200\nLabel tape 12 mm"}))
    name = forms.CharField(label="Name of the pack", max_length=80, required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["template"].queryset = Template.objects.active()

    def clean_products(self):
        found, problems = [], []
        most = {name: Product._meta.get_field(name).max_length for name in ("name", "model_number")}
        for number, line in enumerate(self.cleaned_data["products"].splitlines(), 1):
            # A row that was copied from a spreadsheet has a tab.
            name, _, model = (line if "\t" in line else line.replace(",", "\t", 1)).partition("\t")
            name, model = " ".join(name.split()), " ".join(model.split())
            if not name and not model:
                continue
            if not 2 <= len(name) <= most["name"]:
                problems.append(f"Line {number}: the name must have 2 to {most['name']} characters.")
            elif len(model) > most["model_number"]:
                problems.append(f"Line {number}: the model number is longer than {most['model_number']} characters.")
            found.append((name, model))
        if problems:
            raise ValidationError(problems[:packs.MAX_PROBLEMS])
        return found

    def clean(self):
        data = super().clean()
        data["name"] = data.get("name") or data.get("brand", "")[:80]
        if not data["name"] and "name" not in self.errors:
            self.add_error("name", "Give the pack a name, or fill in the manufacturer.")
        return data


def _brands_here():
    """The manufacturers in this inventory, each once, however it was typed."""
    names = [*Product.objects.exclude(manufacturer="").order_by().values_list("manufacturer", flat=True).distinct(),
             *filter(None, Template.objects.order_by().values_list("details__manufacturer", flat=True))]
    return sorted({name.casefold(): name for name in names}.values(), key=str.casefold)


def _summary(content):
    parts = [("logo", len(content["logos"])), ("category", len(content["categories"])),
             ("group", len(content["groups"])), ("location", len(content["locations"])),
             ("template", len(content.get("templates", []))), ("item", len(content["models"]))]
    return ", ".join(f"{n} {'categories' if word == 'category' and n != 1 else word if n == 1 else word + 's'}"
                     for word, n in parts if n)


def _card(actor, content, pack=None):
    planned = packs.plan(actor, content, pack)
    return {"content": content, "pack": pack, "summary": _summary(content), "new": packs.count_new(planned),
            "used": any(entry["here"] for rows in planned.values() for entry in rows)}


def _page(request, *, add=None, logos=None, problems=(), source=""):
    contents = [(content, None) for content in packs.built_in().values()]
    contents += [(packs.complete(pack.content), pack) for pack in Pack.objects.prefetch_related("logos")]
    known = packs.brands(*(content for content, _ in contents))
    brand = _chosen(request, known)
    if brand:
        contents = [(content, pack) for content, pack in contents if _chosen(request, packs.brands(content))]
    cards = [_card(request.actor, content, pack) for content, pack in contents]
    return render(request, "manage/packs.html", {
        "section": "packs", "add": add or AddPackForm(), "logos": logos or LogosForm(), "share": ShareForm(),
        "ready": [card for card in cards if not card["pack"]], "own": [card for card in cards if card["pack"]],
        "brands": list(known.items()), "brand": brand,
        "problems": problems, "question": _question(problems, source) if problems else ""},
        status=400 if problems else 200)


def _chosen(request, known):
    """The manufacturer in the address, as this list writes it."""
    wanted = request.GET.get("brand", "").casefold()
    return next((name for name in known if name.casefold() == wanted), "")


def _question(problems, source):
    """Something to paste to Claude or another assistant, or to send to whoever made the pack."""
    listed = "\n".join(f"- {problem}" for problem in problems)
    question = ("Please correct this pack for the inventory application “What's in the Box” and give me the whole "
                f"corrected pack.json. The application refused it because:\n{listed}\n")
    return f"{question}\nThis is the pack:\n{source[:60000]}" if source else f"{question}\n(Attach the pack to this message.)"


@needs("catalogue.manage")
@require_safe
def listing(request):
    return _page(request)


@needs("catalogue.manage")
@require_POST
def add(request):
    form = AddPackForm(request.POST, request.FILES)
    if not form.is_valid():
        return _page(request, add=form)
    text, upload = form.cleaned_data["text"], form.cleaned_data["file"]
    try:
        content, pictures = (packs.read_json(text), {}) if text else packs.read_file(upload)
        if text and content["logos"]:
            raise packs.PackError("logos: need pictures, so this pack must be a zip file.")
        pack = packs.store(request.actor, content, pictures)
    except ValidationError as exc:
        return _page(request, add=form, problems=exc.messages, source=text or _readable(upload))
    messages.success(request, f"Added the pack {pack}. Nothing in your inventory has changed yet.")
    return redirect("pack", slug=pack.slug)


def _readable(upload):
    upload.seek(0)
    start = upload.read(60000)
    return "" if start.startswith(b"PK") else start.decode("utf-8", "ignore")


@needs("catalogue.manage")
def new_list(request):
    form = ListForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        try:
            pack = packs.store_products(request.actor, data["name"], data["products"], category=data["category"],
                                        brand=data["brand"], template=data["template"])
        except ValidationError as exc:
            apply_errors(form, exc)
        else:
            messages.success(request, f"Saved the pack {pack}. Tick what you want in your inventory, and add it.")
            return redirect("pack", slug=pack.slug)
    return render(request, "manage/pack_list.html", {
        "section": "packs", "form": form, "categories": Category.objects.active(),
        "brands": sorted({name.casefold(): name for name in [*packs.brands(*packs.built_in().values()), *_brands_here()]}
                         .values(), key=str.casefold)}, status=400 if form.errors else 200)


@needs("catalogue.manage")
@require_POST
def add_logos(request):
    form = LogosForm(request.POST, request.FILES)
    if not form.is_valid():
        return _page(request, logos=form)
    try:
        pack = packs.store_pictures(request.actor, form.cleaned_data["name"], form.cleaned_data["pictures"])
    except ValidationError as exc:
        form.add_error("pictures", exc.messages)
        return _page(request, logos=form)
    messages.success(request, "Added. You can choose these logos when you edit a category.")
    return redirect("pack", slug=pack.slug)


@needs("catalogue.manage")
def detail(request, slug):
    found = packs.find(slug)
    if not found:
        raise Http404
    content, pack = found
    problems = []
    if request.method == "POST":
        try:
            done = packs.take_over(request.actor, content, pack, request.POST.getlist("take"))
        except ValidationError as exc:
            problems = exc.messages
        else:
            added = _summary({"logos": [], **{part: range(done[part]) for part, _ in SECTIONS}})
            more = f"{done['versions']} new version{'' if done['versions'] == 1 else 's'} of items you had" \
                if done["versions"] else ""
            added = ", ".join(filter(None, [added, more]))
            changed = f"{done['looks']} changed their icon or logo" if done["looks"] else ""
            if added or changed:
                messages.success(request, f"{f'Added {added}' if added else ''}{'; ' if added and changed else ''}{changed}.")
            else:
                messages.error(request, "Nothing was ticked, so nothing was added. Tick what you want first.")
            return redirect(request.get_full_path())
    planned = packs.plan(request.actor, content, pack)
    known = packs.brands(content)
    brand = _chosen(request, known)
    if brand:  # what is chosen brings its category along
        planned = {part: [e for e in rows if packs.brand_of(e["row"]).casefold() == brand.casefold()]
                   if part in ("templates", "models") else [] for part, rows in planned.items()}
    ticked = set(request.POST.getlist("take"))
    for entry in (entry for rows in planned.values() for entry in rows):
        entry["ticked"] = entry["key"] in ticked if problems else entry["can"] and not entry.get("similar")
    return render(request, "manage/pack.html", {
        "section": "packs", "content": content, "pack": pack, "problems": problems, "new": packs.count_new(planned),
        "looks": sum(bool(entry["looks_key"]) for entry in planned["categories"]),
        "versions": sum(bool(entry["versions_key"]) for entry in planned["models"]),
        "parts": [(name, label, _by_category(planned[name]) if name in ("templates", "models") else [("", planned[name])])
                  for name, label in SECTIONS if planned[name]], "brands": list(known.items()), "brand": brand,
        "blocked": [label.lower() for name, label in SECTIONS
                    if any(not (e["here"] or e["can"] or e.get("missing") or e.get("clash")) for e in planned[name])]},
        status=400 if problems else 200)


def _by_category(rows):
    found = {}
    for entry in rows:
        found.setdefault(entry["row"]["category"].casefold(), []).append(entry)
    return [(entries[0]["row"]["category"] or "Every category", entries) for entries in found.values()]


@needs("catalogue.manage")
@require_safe
def download(request, slug):
    found = packs.find(slug)
    if not found:
        raise Http404
    return _file(*packs.download(*found))


@needs("inventory.export")
@require_POST
def share(request):
    form = ShareForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Choose a manufacturer from the list." if "brand" in form.errors else "Give the pack a name.")
        return redirect("packs")
    data = form.cleaned_data
    return _file(*packs.make(request.actor, data.pop("name"), **data))


def _file(name, content):
    kind = "application/zip" if name.endswith(".zip") else "application/json"
    return HttpResponse(content, content_type=kind, headers={
        "Content-Disposition": f'attachment; filename="{name}"', "X-Content-Type-Options": "nosniff"})


@needs("catalogue.manage")
@require_POST
def remove(request, slug):
    pack = get_object_or_404(Pack, slug=slug)
    packs.remove(request.actor, pack)
    messages.success(request, f"Removed the pack {pack}. What you added from it is still there.")
    return redirect("packs")
