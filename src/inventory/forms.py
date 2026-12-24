from django import forms

from .csv_io import read_text
from .icons import CATEGORY_ICONS
from .models import COLOURS, Category, Group, Item, Location
from .services import MAX_QUANTITY


def group_choices(current=None):
    """Groups listed under their category, so one choice settles both."""
    groups = Group.objects.active().filter(category__is_archived=False).select_related("category")
    if current:
        groups = groups | Group.objects.filter(pk=current.pk).select_related("category")
    sections = {}
    for group in groups:
        sections.setdefault(group.category.name, []).append((group.pk, group.name))
    return [("", "Choose a group")] + [(name, options) for name, options in sections.items()]


class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ["name", "group", "unit", "description", "manufacturer", "model_number", "part_number",
                  "serial_number", "low_stock_at", "notes"]
        widgets = {
            "name": forms.TextInput(attrs={"autocomplete": "off"}),
            "unit": forms.TextInput(attrs={"list": "units", "autocomplete": "off"}),
            "description": forms.Textarea(attrs={"rows": 3}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    version = forms.IntegerField(widget=forms.HiddenInput, required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["group"].label = "Category and group"
        self.fields["group"].choices = group_choices(self.instance.group if self.instance.pk else None)
        if self.instance.pk:
            self.fields["version"].initial = self.instance.version

    MORE = ["manufacturer", "model_number", "part_number", "serial_number", "low_stock_at", "notes"]

    def more_fields(self):
        return [self[name] for name in self.MORE]

    def more_open(self):
        return any(self[name].value() not in (None, "") or self[name].errors for name in self.MORE)

    def values(self):
        return {name: self.cleaned_data[name] for name in self.Meta.fields}

    def _post_clean(self):
        # The service validates and saves; the form only collects the input.
        pass


class LocationChoice(forms.ModelChoiceField):
    def __init__(self, **kwargs):
        kwargs.setdefault("empty_label", "Choose a location")
        super().__init__(Location.objects.active(), **kwargs)


class StockRowForm(forms.Form):
    location = LocationChoice()
    quantity = forms.IntegerField(min_value=0, max_value=MAX_QUANTITY,
                                  widget=forms.NumberInput(attrs={"inputmode": "numeric"}))


class StockFormSet(forms.BaseFormSet):
    def __init__(self, *args, keep=(), **kwargs):
        self.keep = list(keep)  # archived locations that already hold this item
        super().__init__(*args, **kwargs)

    def add_fields(self, form, index):
        super().add_fields(form, index)
        if self.keep:
            form.fields["location"].queryset = (
                Location.objects.active() | Location.objects.filter(pk__in=self.keep))
        if "DELETE" in form.fields:
            form.fields["DELETE"].label = "Remove"

    def rows(self):
        return [(f.cleaned_data["location"], f.cleaned_data["quantity"]) for f in self.forms
                if f.cleaned_data.get("location") and not f.cleaned_data.get("DELETE")]


def stock_formset(data=None, item=None):
    rows = [{"location": s.location_id, "quantity": s.quantity} for s in item.stock.all()] if item else []
    factory = forms.formset_factory(StockRowForm, formset=StockFormSet, extra=0 if rows else 1, can_delete=True,
                                    max_num=100, validate_max=True, absolute_max=120)
    return factory(data, prefix="stock", initial=rows, keep=[r["location"] for r in rows])


class AdjustForm(forms.Form):
    location = LocationChoice()
    amount = forms.IntegerField(min_value=1, max_value=MAX_QUANTITY,
                                widget=forms.NumberInput(attrs={"inputmode": "numeric"}))
    note = forms.CharField(max_length=200, required=False)

    def __init__(self, *args, item, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["location"].queryset = (
            Location.objects.active() | Location.objects.filter(stock__item=item)).distinct()


class MoveForm(AdjustForm):
    target = LocationChoice()


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "icon", "colour"]

    icon = forms.ChoiceField(choices=[(i, i.replace("-", " ")) for i in CATEGORY_ICONS], initial="package")
    colour = forms.ChoiceField(choices=COLOURS, initial="slate")


class GroupForm(forms.ModelForm):
    category = forms.ModelChoiceField(Category.objects.active(), empty_label=None)

    class Meta:
        model = Group
        fields = ["category", "name"]


class LocationForm(forms.ModelForm):
    class Meta:
        model = Location
        fields = ["kind", "room", "spot"]
        widgets = {"room": forms.TextInput(attrs={"list": "rooms", "autocomplete": "off"})}


class NumberedForm(forms.Form):
    count = forms.IntegerField(label="How many", min_value=1, max_value=60, initial=10)
    kind = forms.ChoiceField(label="Of what", choices=[("box", "Boxes"), ("drawer", "Drawers")])
    room = forms.CharField(label="Room or cabinet they are in", max_length=80,
                           widget=forms.TextInput(attrs={"list": "rooms", "autocomplete": "off"}))


class ImportForm(forms.Form):
    file = forms.FileField(label="CSV file", widget=forms.FileInput(attrs={"accept": ".csv,text/csv"}))
    create_missing = forms.BooleanField(label="Create missing categories, groups and locations", required=False)

    def clean_file(self):
        upload = self.cleaned_data["file"]
        if upload.size > 5 * 1024 * 1024:
            raise forms.ValidationError("This file is larger than 5 MB. Split it into smaller files.")
        return read_text(upload.read())
