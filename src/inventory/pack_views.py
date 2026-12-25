"""Pages for packs: ready-made lists and logos that people can add, take over and share."""
from django import forms
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST, require_safe

from core.web import needs

from . import packs
from .forms import PICTURES
from .models import Pack

SECTIONS = [("categories", "Categories"), ("groups", "Groups"), ("locations", "Locations"), ("templates", "Templates"),
            ("models", "Models")]


class AddPackForm(forms.Form):
    file = forms.FileField(label="Pack file", required=False, widget=forms.FileInput(
        attrs={"accept": ".json,.zip,application/json,application/zip"}))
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
    pictures = ManyFiles(label="Pictures", widget=ManyFiles.widget(attrs={"accept": PICTURES}))


class ShareForm(forms.Form):
    name = forms.CharField(label="Name of the pack", max_length=80)
    models = forms.BooleanField(label="Models, without how many there are", required=False, initial=True)
    templates = forms.BooleanField(label="Templates", required=False, initial=True)
    groups = forms.BooleanField(label="Groups", required=False)
    locations = forms.BooleanField(label="Locations", required=False)


def _summary(content):
    parts = [("logo", len(content["logos"])), ("category", len(content["categories"])),
             ("group", len(content["groups"])), ("location", len(content["locations"])),
             ("template", len(content.get("templates", []))), ("model", len(content["models"]))]
    return ", ".join(f"{n} {'categories' if word == 'category' and n != 1 else word if n == 1 else word + 's'}"
                     for word, n in parts if n)


def _card(actor, content, pack=None):
    planned = packs.plan(actor, content, pack)
    return {"content": content, "pack": pack, "summary": _summary(content), "new": packs.count_new(planned),
            "used": any(entry["here"] for rows in planned.values() for entry in rows)}


def _page(request, *, add=None, logos=None, problems=(), source=""):
    own = Pack.objects.prefetch_related("logos")
    return render(request, "manage/packs.html", {
        "section": "packs", "add": add or AddPackForm(), "logos": logos or LogosForm(), "share": ShareForm(),
        "ready": [_card(request.actor, content) for content in packs.built_in().values()],
        "own": [_card(request.actor, pack.content, pack) for pack in own],
        "problems": problems, "question": _question(problems, source) if problems else ""},
        status=400 if problems else 200)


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
            more = f"{done['versions']} new version{'' if done['versions'] == 1 else 's'} of models you had" \
                if done["versions"] else ""
            added = ", ".join(filter(None, [added, more]))
            changed = f"{done['looks']} changed their icon or logo" if done["looks"] else ""
            if added or changed:
                messages.success(request, f"{f'Added {added}' if added else ''}{'; ' if added and changed else ''}{changed}.")
            else:
                messages.error(request, "Nothing was ticked, so nothing was added. Tick what you want first.")
            return redirect("pack", slug=slug)
    planned = packs.plan(request.actor, content, pack)
    ticked = set(request.POST.getlist("take"))
    for entry in (entry for rows in planned.values() for entry in rows):
        entry["ticked"] = entry["key"] in ticked if problems else entry["can"] and not entry.get("similar")
    return render(request, "manage/pack.html", {
        "section": "packs", "content": content, "pack": pack, "problems": problems, "new": packs.count_new(planned),
        "looks": sum(bool(entry["looks_key"]) for entry in planned["categories"]),
        "versions": sum(bool(entry["versions_key"]) for entry in planned["models"]),
        "parts": [(name, label, planned[name]) for name, label in SECTIONS if planned[name]],
        "blocked": [label.lower() for name, label in SECTIONS
                    if any(not (e["here"] or e["can"] or e.get("missing") or e.get("clash")) for e in planned[name])]},
        status=400 if problems else 200)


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
        messages.error(request, "Give the pack a name.")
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
