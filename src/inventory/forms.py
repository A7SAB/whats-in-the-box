from django import forms

from . import services
from .csv_io import read_text
from .icons import CATEGORY_ICONS
from .models import COLOURS, Category, Group, Item, ItemType, Location, TypeField
from .services import MAX_QUANTITY

PICTURES = "image/jpeg,image/png,image/webp"


def group_sections(current=None):
    """[(category, [groups])], with the groups that can be chosen."""
    groups = Group.objects.active().filter(category__is_archived=False).select_related("category")
    if current:
        groups = groups | Group.objects.filter(pk=current.pk).select_related("category")
    sections = {}
    for group in groups:
        sections.setdefault(group.category, []).append(group)
    return list(sections.items())


NEW = "new"


class ChoiceOrNew(forms.ModelChoiceField):
    """A list that ends with “+ New …”. Choosing that gives NEW instead of a record."""

    def clean(self, value):
        return NEW if value == NEW else super().clean(value)


class ItemForm(forms.ModelForm):
    """Collects the input. What is required depends on the object type, and the service decides that."""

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
    category = forms.CharField(required=False)
    new_category = forms.CharField(label="Name of the new category", max_length=80, required=False)
    new_category_image = forms.FileField(label="Picture", required=False,
                                         widget=forms.FileInput(attrs={"accept": PICTURES}))
    new_category_serials = forms.ChoiceField(
        label="Serial numbers for this category", required=False, initial="hidden",
        choices=Category._meta.get_field("serial_numbers").choices)
    group = ChoiceOrNew(Group.objects.none(), required=False)
    new_group = forms.CharField(label="Name of the new group", max_length=80, required=False)
    type = forms.ModelChoiceField(ItemType.objects.none(), label="Object type", empty_label=None)
    photo = forms.FileField(label="Photo of the item", required=False,
                            widget=forms.FileInput(attrs={"accept": PICTURES}))

    def __init__(self, *args, actor, **kwargs):
        super().__init__(*args, **kwargs)
        self.actor, item = actor, self.instance if self.instance.pk else None
        self.sections = group_sections(item.group if item else None)
        self.fields["group"].queryset = Group.objects.filter(
            pk__in=[group.pk for _, groups in self.sections for group in groups]).select_related("category")
        self.types = list((ItemType.objects.active() | ItemType.objects.filter(pk=item.type_id if item else None))
                          .prefetch_related("fields"))
        self.fields["type"].queryset = ItemType.objects.filter(pk__in=[t.pk for t in self.types])
        self.fields["notes"].required = False
        if item:
            self.fields["version"].initial = item.version
            self.fields["category"].initial = str(item.group.category_id)
            self.fields["type"].initial = item.type_id
            del self.fields["photo"]
        else:
            self.fields["type"].initial = services.general_type().pk
            self.fields["serial_number"] = forms.CharField(
                label="Serial number", required=False, max_length=6000, widget=forms.Textarea(attrs={"rows": 1}))
        if not actor.can("catalogue.manage"):
            for name in ("new_category", "new_category_image", "new_category_serials", "new_group"):
                del self.fields[name]
        else:
            for name in ("new_category", "new_category_serials", "new_group"):
                self.fields[name].must = True
        for kind in self.types:
            for own in kind.fields.all():
                widget = forms.DateInput(attrs={"type": "date"}) if own.kind == "date" else forms.TextInput(
                    attrs={"inputmode": "decimal"} if own.kind == "number" else {})
                self.fields[f"x_{own.key}"] = forms.CharField(
                    label=own.label, required=False, max_length=200, widget=widget,
                    initial=item.extra.get(own.key, "") if item else "")
                # Only required while this type is chosen, so the service checks it. This is for the label.
                self.fields[f"x_{own.key}"].must = own.required

    TYPED = ItemType.RULES

    def typed_fields(self):
        return [self[name] for name in self.TYPED]

    def more_open(self):
        return any(self[name].value() not in (None, "") or self[name].errors
                   for name in [*self.TYPED, "notes", "low_stock_at"])

    def own_details(self):
        """[(type, [fields])] for the parts of the form that belong to one type."""
        return [(kind, [self[f"x_{own.key}"] for own in kind.fields.all()]) for kind in self.types if kind.fields.all()]

    def categories(self):
        current = self.instance.group.category_id if self.instance.pk else None
        return Category.objects.active() | Category.objects.filter(pk=current)

    def clean(self):
        data = super().clean()
        choice, group = data.get("category", ""), data.get("group")
        if choice == "new" and "new_category" in self.fields:
            if not data.get("new_category"):
                self.add_error("new_category", "Give the new category a name.")
        elif group == NEW:
            if "new_group" not in self.fields:
                self.add_error("group", "Your account can't create groups. Choose one from the list.")
            elif not data.get("new_group"):
                self.add_error("new_group", "Give the new group a name.")
            elif not Category.objects.active().filter(pk=choice if choice.isascii() and choice.isdigit() else 0).exists():
                self.add_error("category", "Choose a category.")
        elif group is None:
            if not choice.isascii() or not choice.isdigit():
                self.add_error("category", "Choose a category.")
            else:
                # No group chosen: “General” is the obvious place, else the first one.
                options = Group.objects.active().filter(category=choice)
                data["group"] = options.filter(name__iexact="General").first() or options.first()
                if data["group"] is None:
                    self.add_error("group", "This category has no groups. Add one first.")
        elif choice.isdigit() and str(group.category_id) != choice:
            self.add_error("group", "This group belongs to another category. Choose the group again.")
        return data

    def serials(self):
        """Serial numbers, one per line. Each becomes an item of its own."""
        lines = [line.strip() for line in self.cleaned_data.get("serial_number", "").splitlines()]
        return [line for line in lines if line] or [""]

    def values(self):
        values = {name: self.cleaned_data[name] for name in self.Meta.fields}
        extra = {name[2:]: value for name, value in self.cleaned_data.items() if name.startswith("x_")}
        return {**values, "type": self.cleaned_data["type"], "extra": extra}

    def _post_clean(self):
        # The service validates and saves; the form only collects the input.
        pass


class LocationChoice(forms.ModelChoiceField):
    def __init__(self, **kwargs):
        kwargs.setdefault("empty_label", "Choose a location")
        super().__init__(Location.objects.active(), **kwargs)


class LocationOrNew(ChoiceOrNew, LocationChoice):
    pass


class StockRowForm(forms.Form):
    location = LocationOrNew()
    new_room = forms.CharField(label="Room or cabinet", max_length=80, required=False, widget=forms.TextInput(
        attrs={"list": "rooms", "autocomplete": "off"}))
    new_spot = forms.CharField(label="Shelf, drawer or bin", max_length=80, required=False)
    quantity = forms.IntegerField(min_value=0, max_value=MAX_QUANTITY,
                                  widget=forms.NumberInput(attrs={"inputmode": "numeric"}))


class StockFormSet(forms.BaseFormSet):
    def __init__(self, *args, keep=(), may_create=False, **kwargs):
        self.keep = list(keep)  # archived locations that already hold this item
        self.may_create = may_create
        super().__init__(*args, **kwargs)

    def add_fields(self, form, index):
        super().add_fields(form, index)
        if self.keep:
            form.fields["location"].queryset = (
                Location.objects.active() | Location.objects.filter(pk__in=self.keep))
        if self.may_create:
            form.fields["new_room"].must = True
            form.fields["location"].choices = [*form.fields["location"].choices, (NEW, "+ New location")]
        else:
            del form.fields["new_room"], form.fields["new_spot"]
        if "DELETE" in form.fields:
            form.fields["DELETE"].label = "Remove"

    def clean(self):
        for form in self.forms:
            if form.cleaned_data.get("location") == NEW and not form.cleaned_data.get("DELETE"):
                if not self.may_create:
                    form.add_error("location", "Your account can't create locations. Choose one from the list.")
                elif not form.cleaned_data.get("new_room"):
                    form.add_error("new_room", "Say which room or cabinet it is.")

    def rows(self, actor):
        """[(location, quantity)], creating the new locations on the way."""
        rows, made = [], {}
        for form in self.forms:
            data = form.cleaned_data
            if not data.get("location") or data.get("DELETE"):
                continue
            place = data["location"]
            if place == NEW:
                key = (data["new_room"].lower(), data["new_spot"].lower())
                place = made.get(key) or Location.objects.active().filter(
                    room__iexact=data["new_room"], spot__iexact=data["new_spot"]).first()
                place = made[key] = place or services.save_entry(
                    actor, Location, room=data["new_room"], spot=data["new_spot"])
            rows.append((place, data["quantity"]))
        return rows


def stock_formset(data=None, item=None, like=None, place=None, may_create=False):
    """`like` is a similar item, whose location is suggested for the new one."""
    rows = [{"location": s.location_id, "quantity": s.quantity} for s in item.stock.all()] if item else []
    if like and data is None and (first := like.stock.first()):
        rows = [{"location": first.location_id}]
    elif place and data is None:
        rows = [{"location": place.pk}]
    factory = forms.formset_factory(StockRowForm, formset=StockFormSet, extra=0 if rows else 1, can_delete=True,
                                    max_num=100, validate_max=True, absolute_max=120)
    return factory(data, prefix="stock", initial=rows, keep=[r["location"] for r in rows] if item else (),
                   may_create=may_create)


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
        fields = ["name", "icon", "colour", "serial_numbers", "default_type"]

    image = forms.FileField(label="Picture", required=False, widget=forms.FileInput(attrs={"accept": PICTURES}))
    remove_image = forms.BooleanField(label="Remove the picture and use the icon", required=False)
    default_type = forms.ModelChoiceField(ItemType.objects.active(), label="Usual object type", required=False,
                                          empty_label="No preference")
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


class TypeForm(forms.ModelForm):
    class Meta:
        model = ItemType
        fields = ["name", "description", "one_of_a_kind", *(f"need_{name}" for name in ItemType.RULES)]


class TypeFieldForm(forms.Form):
    id = forms.IntegerField(required=False, widget=forms.HiddenInput)
    label = forms.CharField(label="Name of the detail", max_length=40)
    kind = forms.ChoiceField(label="Kind", choices=TypeField.Kind.choices)
    required = forms.BooleanField(label="Must be filled in", required=False)


def type_fields_formset(data=None, kind=None):
    initial = [{"id": f.pk, "label": f.label, "kind": f.kind, "required": f.required}
               for f in kind.fields.all()] if kind else []
    factory = forms.formset_factory(TypeFieldForm, extra=0, can_delete=True, max_num=12, validate_max=True,
                                    absolute_max=20)
    return factory(data, prefix="own", initial=initial)


class LendForm(AdjustForm):
    person = forms.CharField(label="Who is it for", max_length=120, widget=forms.TextInput(
        attrs={"autocomplete": "off", "list": "borrowers"}))
    due = forms.DateField(label="Due back", required=False, widget=forms.DateInput(attrs={"type": "date"}))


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
