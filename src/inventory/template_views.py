"""Pages for the settings of one model, and for templates."""
from django import forms
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models import Count
from django.db.models.functions import Lower
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST, require_safe

from core.web import apply_errors, attempt, needs

from . import setups
from .forms import PICTURES
from .models import Category, Product, Template
from .setup_form import SetupForm
from .views import _picture

FOLLOWED = {"": "As its category", "label": "Only a label", "counted": "A count", "pieces": "Each piece"}


@needs("items.edit")
def model_setup(request, pk):
    product = get_object_or_404(Product.objects.select_related("category", "template", "alert_place"), pk=pk)
    form = SetupForm(request.POST or None, setup=setups.setup_of(product), actor=request.actor, locks=product.locks,
                     values=setups._values(product), with_place=True, place=product.alert_place)
    problems = []
    if request.method == "POST" and form.is_valid():
        version = request.POST.get("version", "")
        try:
            product = setups.change_setup(
                request.actor, product, form.setup, place=form.place, values=form.values,
                expected_version=int(version) if version.isascii() and version.isdigit() and len(version) < 10 else 0)
        except ValidationError as exc:
            rest = form.take_errors(exc)
            problems = rest.messages if rest else []
        else:
            messages.success(request, "Settings saved.")
            if "template" in request.POST and request.actor.can("items.add"):
                _keep_as_template(request, product)
            return redirect("model", pk)
    return render(request, "inventory/model_setup.html", {
        "product": product, "setup_form": form, "problems": problems, "nav": "catalogue",
        "version": request.POST.get("version", product.version)})


def _keep_as_template(request, product):
    try:
        template = setups.template_from(request.actor, Product.objects.get(pk=product.pk))
    except ValidationError as exc:
        messages.error(request, " ".join(exc.messages))
        return
    if template:
        messages.success(request, f"“{template}” is a template now. You can choose it when you add something.")
    else:
        messages.info(request, "No new template was needed: there is one with these settings, or everything is as usual.")


class TemplateForm(forms.Form):
    LABELS = {"name": "Name of the item"}

    name = forms.CharField(label="Name of the template", max_length=160)
    category = forms.ModelChoiceField(Category.objects.none(), required=False, empty_label="For everything")
    photo = forms.FileField(label="Picture", required=False, widget=forms.FileInput(attrs={"accept": PICTURES}))
    remove_photo = forms.BooleanField(label="Remove the picture", required=False)
    version = forms.IntegerField(required=False, widget=forms.HiddenInput)

    def __init__(self, *args, template=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].must = True
        self.fields["category"].queryset = Category.objects.active() | Category.objects.filter(
            pk=template and template.category_id)
        if template:
            self.initial = {"name": template.name, "category": template.category_id, "version": template.version}
        if not template or not template.image:
            del self.fields["remove_photo"]
        for name in setups.DETAILS:
            field = Product._meta.get_field(name)
            self.fields[f"detail_{name}"] = forms.CharField(
                label=self.LABELS.get(name) or field.verbose_name[:1].upper() + field.verbose_name[1:],
                max_length=field.max_length, required=False, initial=template.details.get(name, "") if template else "",
                widget=forms.Textarea(attrs={"rows": 3}) if name == "description" else forms.TextInput)

    def details(self):
        return [self[f"detail_{name}"] for name in setups.DETAILS]

    def values(self):
        data = self.cleaned_data
        return {"category": data["category"], "image": data["photo"], "remove_image": data.get("remove_photo", False),
                "details": {name: data[f"detail_{name}"] for name in setups.DETAILS}}


def _about(template):
    """One line on what a template does."""
    setup = setups.clean_setup(template.setup)
    parts = [FOLLOWED[setup["tracking"]]]
    for what, names in (("asks for", [a["label"] for a in setup["attributes"]]),
                        ("labels", [c["name"] for c in setup["conditions"]]),
                        ("locked", [setups.PARTS[part].lower() for part in setup["locks"]])):
        if names:
            parts.append(f"{what}: {', '.join(names)}")
    return "; ".join(parts) + "."


@needs("templates.manage")
@require_safe
def listing(request):
    sections = {}
    for template in Template.objects.select_related("category").annotate(used=Count("products")).order_by(
            Lower("category__name").asc(nulls_first=True), "is_archived", Lower("name"), "pk"):
        template.about = _about(template)
        sections.setdefault(template.category, []).append(template)
    return render(request, "manage/templates.html", {"section": "templates", "sections": list(sections.items())})


@needs("templates.manage")
def template_form(request, pk=None):
    template = get_object_or_404(Template.objects.annotate(used=Count("products")), pk=pk) if pk else None
    form = TemplateForm(request.POST or None, request.FILES or None, template=template)
    setup_form = SetupForm(request.POST or None, setup=template.setup if template else {}, actor=request.actor,
                           with_locks=True)
    setup_form.quiet(form)
    if request.method == "POST" and setup_form.is_valid() & form.is_valid():
        name, values = form.cleaned_data["name"], {**form.values(), "setup": setup_form.setup}
        try:
            if template and "clone" in request.POST:
                saved = setups.clone_template(request.actor, template, "" if name == template.name else name, **values)
            else:
                saved = setups.save_template(request.actor, template, name=name, **values,
                                             expected_version=(form.cleaned_data["version"] or 0) if template else None)
        except ValidationError as exc:
            if rest := setup_form.take_errors(exc):
                apply_errors(form, rest)
        else:
            messages.success(request, f"Saved {saved}.")
            return redirect("templates")
    return render(request, "manage/template_form.html", {
        "section": "templates", "form": form, "setup_form": setup_form, "template_name": template.name if template else "",
        "used": template.used if template else 0, "picture": template if template and template.image else None,
        "details": form.details(), "details_open": any(f.value() or f.errors for f in [*form.details(), form["photo"]])})


@needs("templates.manage", "items.add")
@require_safe
def template_image(request, pk):
    return _picture(get_object_or_404(Template.objects.exclude(image=""), pk=pk).image)


@needs("templates.manage")
@require_POST
def template_action(request, pk):
    template = get_object_or_404(Template, pk=pk)
    action = request.POST.get("action")
    if action == "clone":
        if copy := attempt(request, setups.clone_template, request.actor, template):
            messages.success(request, f"Made {copy}. Give it a name and change what you like.")
            return redirect("template_edit", copy.pk)
    elif action == "delete":
        attempt(request, setups.delete_template, request.actor, template,
                success=f"Deleted {template}. What was made with it is still there.")
    elif action in ("archive", "restore"):
        attempt(request, setups.set_template_archived, request.actor, template, action == "archive",
                success=f"{'Archived' if action == 'archive' else 'Restored'} {template}.")
    return redirect("templates")
