from zlib import crc32

from django import forms
from django.core.exceptions import ValidationError
from django.utils.html import format_html, format_html_join

from accounts.models import User

from . import services, setups
from .csv_io import read_text
from .icons import CATEGORY_ICONS
from .models import COLOURS, Category, CategoryField, Group, Location, Logo, Product, SavedFilter, Template, Variant
from .services import MAX_QUANTITY

PICTURES = "image/jpeg,image/png,image/webp"


NEW = "new"


class ChoiceOrNew(forms.ModelChoiceField):
    """A list that ends with “+ New …”. Choosing that gives NEW instead of a record."""

    def clean(self, value):
        return NEW if value == NEW else super().clean(value)


def _numeric(value):
    return int(value) if value.isascii() and value.isdigit() and len(value) < 10 else 0


class PersonChoice(forms.ModelChoiceField):
    """People with an account, by the name that others know."""

    def __init__(self, **kwargs):
        kwargs.setdefault("empty_label", "Choose a person")
        super().__init__(User.objects.filter(is_active=True), **kwargs)

    def label_from_instance(self, user):
        return user.display_name


class GroupChoices(forms.ModelMultipleChoiceField):
    widget = forms.CheckboxSelectMultiple


class Suggest(forms.TextInput):
    """A text field that suggests what is in a list, and takes anything else as well."""

    def __init__(self, names):
        super().__init__(attrs={"autocomplete": "off"})
        self.names = names

    def render(self, name, value, attrs=None, renderer=None):
        field = super().render(name, value, {**(attrs or {}), "list": f"{name}_names"}, renderer)
        return format_html('{}<datalist id="{}_names">{}</datalist>', field, name,
                           format_html_join("", '<option value="{}">', ((n,) for n in self.names)))


def value_field(label, kind, choices=(), must=False):
    """A field for one detail or attribute. The service checks the value; `must` is only for the label."""
    if kind == "date":
        widget = forms.DateInput(attrs={"type": "date"})
    elif kind == "yesno":
        widget = forms.Select(choices=[("", "Not set"), ("yes", "Yes"), ("no", "No")])
    elif kind in ("choice", "colour"):
        widget = Suggest([choice["name"] for choice in choices])
    else:
        widget = forms.TextInput(attrs={"inputmode": "decimal"} if kind == "number" else {})
    field = forms.CharField(label=label, required=False, max_length=200, widget=widget)
    field.must = must
    return field


def value_name(label):
    """The name of the field for an attribute. The same for a template and for the model that is made from it."""
    return f"v_{crc32(label.casefold().encode()):x}"


class SharedForm(forms.ModelForm):
    """What all pieces of a model share. Collects the input; the service validates and saves."""

    class Meta:
        model = Product
        fields = ["name", "manufacturer", "model_number", "part_number", "description", "unit", "usual_location",
                  "low_stock_at"]
        widgets = {
            "name": forms.TextInput(attrs={"autocomplete": "off"}),
            "manufacturer": forms.TextInput(attrs={"list": "brands", "autocomplete": "off"}),
            "unit": forms.TextInput(attrs={"list": "units", "autocomplete": "off"}),
            "description": forms.Textarea(attrs={"rows": 3}),
        }

    category = forms.CharField(required=False)
    photo = forms.FileField(label="Photo", required=False, widget=forms.FileInput(attrs={"accept": PICTURES}))
    remove_photo = forms.BooleanField(label="Remove the photo", required=False)

    TYPED = ["manufacturer", "model_number", "part_number", "description"]
    shared = True  # False where the shared details are only mentioned, not asked

    def __init__(self, *args, product=None, **kwargs):
        super().__init__(*args, instance=product, **kwargs)
        self.product = product
        self.fields["unit"].required = False
        places = Location.objects.active()
        if product:
            self.fields["category"].initial = str(product.category_id)
            places = places | Location.objects.filter(pk=product.usual_location_id)
        self.fields["usual_location"].queryset = places
        self.fields["usual_location"].empty_label = "Not set"
        if not (product and product.image):
            del self.fields["remove_photo"]
        if product:
            self._fit_alert(setups.setup_of(product), locked="alert" in product.locks)

    def _fit_alert(self, setup, locked=False):
        """Ask for the number of the low alert in the way it is used, or not at all."""
        if setup["tracking"] == Product.Follow.LABEL:
            del self.fields["low_stock_at"], self.fields["unit"]
            return
        field, scope = self.fields["low_stock_at"], setup["alert"]["scope"]
        if scope != Product.Scope.TOTAL:
            field.label = f"Warn when {'a version' if scope == Product.Scope.VERSION else 'the place'} is at or below"
        if locked:
            field.disabled, field.help_text = True, "The template decides this."
            self.initial["low_stock_at"] = setup["alert"]["at"]

    def categories(self):
        current = self.product.category_id if self.product else None
        return Category.objects.active() | Category.objects.filter(pk=current)

    def typed_fields(self):
        return [self[name] for name in self.TYPED]

    def more_open(self):
        return any(self[name].value() not in (None, "") or self[name].errors
                   for name in [*self.TYPED, "low_stock_at", "usual_location"] if name in self.fields)

    def _category(self, data):
        """The chosen category, or an error on the field."""
        category = self.categories().filter(pk=_numeric(data.get("category") or "")).first()
        if category is None:
            self.add_error("category", "Choose a category.")
        return category

    def clean(self):
        data = super().clean()
        data["category"] = self._category(data)
        return data

    def shared_values(self):
        return {name: self.cleaned_data[name] for name in [*self.Meta.fields, "category"]
                if name in self.cleaned_data}

    def _post_clean(self):
        pass


class ProductForm(SharedForm):
    version = forms.IntegerField(widget=forms.HiddenInput, required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["version"].initial = self.product.version


class ItemForm(SharedForm):
    """The details of one piece or counted amount, together with those of its model.

    It is used for adding, where the model can be an existing or a new one, and for editing.
    """

    model = ChoiceOrNew(Product.objects.none(), label="Model", required=False)
    notes = forms.CharField(max_length=4000, required=False, widget=forms.Textarea(attrs={"rows": 3}))
    groups = GroupChoices(Group.objects.none(), required=False)
    new_group = forms.CharField(label="New group", max_length=80, required=False)
    owned = forms.ChoiceField(label="Owned by", required=False, initial="company", widget=forms.RadioSelect,
                              choices=[("company", "The company"), ("me", "Me"), ("other", "Somebody else")])
    owner_user = PersonChoice(label="Their name", required=False)
    owner_person = forms.CharField(label="Not in the list? Type a name", max_length=120, required=False,
                                   widget=forms.TextInput(attrs={"autocomplete": "off"}))

    def __init__(self, *args, actor, product=None, held=(), **kwargs):
        super().__init__(*args, product=product, **kwargs)
        self.actor = actor
        self.fields["groups"].queryset = Group.objects.active() | Group.objects.filter(pk__in=[g.pk for g in held])
        self.fields["name"].required = False  # an existing model has one; clean() asks for it otherwise
        self.fields["name"].must = True
        if not actor.can("catalogue.manage"):
            del self.fields["new_group"]
        self.detailed = [c for c in self.categories().prefetch_related("fields") if c.fields.all()]
        for category in self.detailed:
            for own in category.fields.all():
                self.fields[f"x_{own.key}"] = value_field(own.label, own.kind, must=own.required)

    def _ask(self, setup, product=None, variant=None):
        """Add fields for what a model with these settings wants to know. `product` is one that exists already."""
        self.setup, self.follow = setup, product.follow if product else setup["tracking"]
        for row in setup["attributes"]:
            if row["level"] != "item" or not product:
                self.fields[value_name(row["label"])] = value_field(
                    row["label"], row["kind"], row["choices"], must=row["required"] or row["level"] == "version")
        if product and self.version_fields():
            versions = product.variants.active() | product.variants.filter(pk=variant.pk if variant else None)
            if versions.exists():
                field = self.fields["variant"] = ChoiceOrNew(
                    versions, label="Version", required=False, empty_label=None if variant else "Choose a version")
                field.choices, field.must = [*field.choices, (NEW, "+ New version")], True
        if setup["batches"]:
            self.fields["batch"] = forms.CharField(label="Batch", max_length=80, required=False,
                                                   widget=forms.TextInput(attrs={"autocomplete": "off"}))
            self.fields["expires"] = forms.DateField(label="Expires on", required=False,
                                                     widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"))

    def _of_level(self, level):
        return [self[value_name(row["label"])] for row in self.setup["attributes"]
                if row["level"] == level and value_name(row["label"]) in self.fields]

    def item_fields(self):
        return self._of_level("item")

    def version_fields(self):
        return self._of_level("version")

    def piece_fields(self):
        return self._of_level("piece")

    def _own_values(self, product, level):
        """{Attribute.key: what was typed}, for the attributes of this level."""
        return {own.key: self.cleaned_data[value_name(own.label)] for own in product.own_attributes(level)
                if value_name(own.label) in self.cleaned_data}

    def version_typed(self):
        return bool(self.cleaned_data.get("variant") or any(f.value() for f in self.version_fields()))

    def chosen_version(self, product):
        """The version from the list, or the one with the values that were typed."""
        chosen = self.cleaned_data.get("variant")
        if isinstance(chosen, Variant):
            return chosen
        given = self._own_values(product, "version")
        if "variant" in self.fields and chosen != NEW and not any(given.values()):
            raise ValidationError({"variant": "Choose which version this is."})
        return setups.version_for(self.actor, product, given)

    def batch_values(self):
        return {name: self.cleaned_data[name] for name in ("batch", "expires") if name in self.fields}

    def explain(self, exc, product=None):
        """Services name an error after what they store. Put it with the field that it is about."""
        if hasattr(exc, "error_dict"):
            names = {f"value:{row['label']}": value_name(row["label"]) for row in self.setup["attributes"]}
            for own in product.own_attributes() if product else ():
                names[own.key] = names[f"x_{own.key}"] = value_name(own.label)
            exc.error_dict = {names.get(name, name): errors for name, errors in exc.error_dict.items()}
        return exc

    def own_details(self):
        """[(category, [fields])] for the parts of the form that belong to one category."""
        return [(c, [self[f"x_{own.key}"] for own in c.fields.all()]) for c in self.detailed]

    def _clean_owner(self, data):
        if data.get("owned") == "other" and bool(data.get("owner_user")) == bool(data.get("owner_person")):
            self.add_error("owner_user", "Choose somebody from the list or type a name, not both."
                           if data.get("owner_user") else "Choose who owns it, or type a name.")

    def owner_values(self):
        data = self.cleaned_data
        if data.get("owned") == "me":
            return {"owner": self.actor.user, "owner_name": ""}
        if data.get("owned") == "other":
            return {"owner": data["owner_user"], "owner_name": data["owner_person"]}
        return {"owner": None, "owner_name": ""}

    def _need_name(self, data):
        if not data.get("name") and "name" not in self.errors:
            self.add_error("name", "Give it a name.")

    def extra_values(self, product):
        return {**{name[2:]: value for name, value in self.cleaned_data.items() if name.startswith("x_")},
                **self._own_values(product, "piece")}

    def chosen_groups(self):
        """The ticked groups, and the new one if a name was typed."""
        groups, name = list(self.cleaned_data["groups"]), self.cleaned_data.get("new_group")
        if name:
            try:
                group = Group.objects.active().filter(name__iexact=name).first() or services.save_entry(
                    self.actor, Group, name=name)
            except ValidationError as exc:
                raise ValidationError({"new_group": exc.messages}) from exc
            groups.append(group)
        return groups


class AddForm(ItemForm):
    new_category = forms.CharField(label="Name of the new category", max_length=80, required=False)
    new_category_image = forms.FileField(label="Picture", required=False,
                                         widget=forms.FileInput(attrs={"accept": PICTURES}))
    new_category_tracking = forms.ChoiceField(label="How to follow things in it", required=False, initial="counted",
                                              choices=Category.Tracking.choices)
    serials = forms.CharField(label="Serial numbers", required=False, max_length=30_000,
                              widget=forms.Textarea(attrs={"rows": 1, "autocomplete": "off", "spellcheck": "false"}))
    template = forms.ModelChoiceField(Template.objects.none(), label="Start from a template", required=False,
                                      empty_label="No template")
    no_template = forms.BooleanField(label="Don't make a template", required=False)

    def __init__(self, *args, unsorted=None, setup=None, **kwargs):
        """`setup` replaces the settings of the template, for when somebody changes those in the same form."""
        super().__init__(*args, **kwargs)
        self.fields["template"].queryset = Template.objects.active().select_related("category")
        self.chosen, self.start = self.chosen_in(self.data if self.is_bound else self.initial)
        if self.chosen:
            self._ask(setups.setup_of(self.chosen), self.chosen)
        else:
            self._ask(setups.clean_setup(setup or (self.start.setup if self.start else {})))
            self._fit_alert(self.setup, "alert" in self.setup["locks"] and not self.actor.can("templates.manage"))
        # A counted thing is never “none” when it is added. Something with only a label may be.
        labels = [(c["id"], c["name"]) for c in self.setup["conditions"] if self.by_label or c["meaning"] != "none"]
        if labels:
            self.fields["condition"] = forms.ChoiceField(
                label="How is it now?" if self.by_label else "Condition", choices=labels, required=False,
                widget=forms.RadioSelect)
            if self.initial.get("condition") not in dict(labels):
                self.initial["condition"] = labels[0][0]
        # “Unsorted” is for things that were put in by scanning, without any of this.
        self.fields["groups"].queryset = self.fields["groups"].queryset.exclude(pk=unsorted)
        self.fields["model"].queryset = Product.objects.filter(category__is_archived=False).select_related("category")
        if self.actor.can("catalogue.manage"):
            for name in ("new_category", "new_category_tracking"):
                self.fields[name].must = True
        else:
            for name in ("new_category", "new_category_image", "new_category_tracking"):
                del self.fields[name]

    @staticmethod
    def chosen_in(given):
        """(model, template) that are chosen now. A model that exists goes before a template."""
        product = Product.objects.filter(pk=_numeric(str(given.get("model") or "")), category__is_archived=False) \
            .select_related("category", "usual_location").prefetch_related("attributes__attribute").first()
        template = None if product else Template.objects.active().filter(
            pk=_numeric(str(given.get("template") or ""))).select_related("category").first()
        return product, template

    @property
    def by_label(self):
        return self.follow == Product.Follow.LABEL

    def more_open(self):
        """The number that a template fills in is no reason to unfold everything."""
        return any(self[name].value() not in (None, "") or self[name].errors for name in [*self.TYPED, "usual_location"]) \
            or "low_stock_at" in self.fields and (bool(self["low_stock_at"].errors) or not self.start
                                                  and self["low_stock_at"].value() not in (None, ""))

    def template_sections(self):
        """[(category or None, [templates])]: first those of the chosen category, then those for anything."""
        sections = {}
        for template in self.fields["template"].queryset:
            sections.setdefault(template.category, []).append(template)
        chosen = str(self["category"].value() or "")
        return sorted(sections.items(), key=lambda s: (
            0 if s[0] and str(s[0].pk) == chosen else 1 if s[0] is None else 2, str(s[0] or "").lower()))

    def item_values(self):
        """The attributes that are the same for all, by their name."""
        return {row["label"]: self.cleaned_data[value_name(row["label"])] for row in self.setup["attributes"]
                if row["level"] == "item"}

    def is_none(self):
        """Somebody notes down that there is none of it."""
        chosen = self.cleaned_data.get("condition")
        return self.by_label and any(c["id"] == chosen and c["meaning"] == "none" for c in self.setup["conditions"])

    def sections(self):
        """[(category, [models])] for the list of models."""
        sections = {}
        for product in self.fields["model"].queryset.order_by("category__name", "name", "manufacturer", "id"):
            sections.setdefault(product.category, []).append(product)
        return list(sections.items())

    def clean(self):
        data = forms.ModelForm.clean(self)
        self._clean_owner(data)
        model = data.get("model")
        if isinstance(model, Product):
            data["category"] = model.category  # the model decides, whatever else was filled in
            return data
        if data.get("category") == NEW and "new_category" in self.fields:
            if not data.get("new_category"):
                self.add_error("new_category", "Give the new category a name.")
        else:
            data["category"] = self._category(data)
        self._need_name(data)
        return data

    def serial_list(self):
        return [line.strip() for line in self.cleaned_data.get("serials", "").splitlines() if line.strip()]


class EditForm(ItemForm):
    """Shared details are only here while this is the only record of its model. With more, they
    are changed on the model's own page, where it is clear that it is about all of them."""

    version = forms.IntegerField(widget=forms.HiddenInput, required=False)
    model_version = forms.IntegerField(widget=forms.HiddenInput, required=False)
    serial_number = forms.CharField(max_length=120, required=False)
    about = forms.CharField(label="About this one", max_length=4000, required=False,
                            widget=forms.Textarea(attrs={"rows": 2}))

    def __init__(self, *args, item, unsorted=None, **kwargs):
        groups = list(item.groups.all())
        initial = {
            "version": item.version, "model_version": item.product.version, "serial_number": item.serial_number,
            "about": item.description, "notes": item.notes, "model": item.product_id,
            # Whoever opens a scanned-in thing here is sorting it, so it leaves “Unsorted” unless ticked again.
            "groups": [g.pk for g in groups if g != unsorted],
            "owned": "company" if not item.is_personal else "me" if item.owner == kwargs["actor"].user else "other",
            "owner_user": item.owner_id, "owner_person": "" if item.owner_id else item.owner_name,
            **{f"x_{key}": value for key, value in item.extra.items()}}
        initial.update({value_name(own.label): item.extra.get(own.key, "") for own in item.product.own_attributes("piece")},
                       variant=item.variant_id, batch=item.batch, expires=item.expires)
        super().__init__(*args, product=item.product, held=groups, initial=initial, **kwargs)
        self.item, self.was_unsorted = item, unsorted in groups
        self._ask(setups.setup_of(item.product), item.product, item.variant)
        if item.product.by_label and not item.is_piece:
            del self.fields["serial_number"]
        if self.actor.can("holders.manage"):
            if item.owner_id:  # an account that was deactivated stays in the list
                self.fields["owner_user"].queryset |= User.objects.filter(pk=item.owner_id)
        else:
            for name in ("owned", "owner_user", "owner_person"):
                del self.fields[name]
        self.shared = not item.product.items.exclude(pk=item.pk).exists()
        self.fields["model"].queryset = (
            Product.objects.filter(category__is_archived=False) | Product.objects.filter(pk=item.product_id)
        ).select_related("category")
        if not self.shared:
            for name in [*self.Meta.fields, "category", "photo", "remove_photo"]:
                self.fields.pop(name, None)

    def other_models(self):
        return self.fields["model"].queryset.exclude(pk=self.product.pk).order_by("name", "manufacturer", "id")

    def moving(self):
        """The other model that this should become a part of, or None."""
        model = self.cleaned_data.get("model")
        return model if isinstance(model, Product) and model.pk != self.product.pk else None

    def clean(self):
        data = forms.ModelForm.clean(self)
        self._clean_owner(data)
        if data.get("model") == NEW:
            self.add_error("model", "Choose a model from the list.")
        elif self.shared and not self.moving():
            data["category"] = self._category(data)
            self._need_name(data)
        return data

    def own_values(self):
        data = self.cleaned_data
        serial = {"serial_number": data["serial_number"]} if "serial_number" in self.fields else {}
        return {**serial, **self.batch_values(), "description": data["about"], "notes": data["notes"]}


class LocationChoice(forms.ModelChoiceField):
    def __init__(self, **kwargs):
        kwargs.setdefault("empty_label", "Choose a location")
        super().__init__(Location.objects.active(), **kwargs)


class LocationOrNew(ChoiceOrNew, LocationChoice):
    pass


class StockRowForm(forms.Form):
    location = LocationOrNew()
    new_room = forms.CharField(label="Room", max_length=80, required=False, widget=forms.TextInput(
        attrs={"list": "rooms", "autocomplete": "off"}))
    new_cabinet = forms.CharField(label="Inside which cabinet, rack or shelf", max_length=80, required=False,
                                  widget=forms.TextInput(attrs={"list": "cabinets", "autocomplete": "off"}))
    new_spot = forms.CharField(label="Its own name", max_length=80, required=False)
    quantity = forms.IntegerField(min_value=0, max_value=MAX_QUANTITY, required=False,
                                  widget=forms.NumberInput(attrs={"inputmode": "numeric"}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["quantity"].must = True


class StockFormSet(forms.BaseFormSet):
    def __init__(self, *args, keep=(), may_create=False, only_places=False, **kwargs):
        self.keep = list(keep)  # archived locations that already hold this item
        self.only_places = only_places  # nobody counts it, so don't ask how many
        self.may_create = may_create
        super().__init__(*args, **kwargs)

    def add_fields(self, form, index):
        super().add_fields(form, index)
        if self.only_places:
            del form.fields["quantity"]
        if self.keep:
            form.fields["location"].queryset = (
                Location.objects.active() | Location.objects.filter(pk__in=self.keep))
        if self.may_create:
            form.fields["new_room"].must = True
            form.fields["location"].choices = [*form.fields["location"].choices, (NEW, "+ New location")]
        else:
            del form.fields["new_room"], form.fields["new_cabinet"], form.fields["new_spot"]
        if "DELETE" in form.fields:
            form.fields["DELETE"].label = "Remove"

    def clean(self):
        for form in self.forms:
            if form.cleaned_data.get("location") == NEW and not form.cleaned_data.get("DELETE"):
                if not self.may_create:
                    form.add_error("location", "Your account can't create locations. Choose one from the list.")
                elif not form.cleaned_data.get("new_room"):
                    form.add_error("new_room", "Say which room it is.")

    def rows(self, actor, serials=0, amounts=None, otherwise=1):
        """[(location, quantity)], creating the new locations on the way.

        With one location and no quantity, the number of serial numbers says how many there are.
        Where nobody counts, `amounts` has what each location id keeps, and any other gets `otherwise`.
        """
        used = [f for f in self.forms if f.cleaned_data.get("location") and not f.cleaned_data.get("DELETE")]
        rows, made = [], {}
        for form in self.forms:
            data = form.cleaned_data
            if not data.get("location") or data.get("DELETE"):
                continue
            place = data["location"]
            if place == NEW:
                where = dict(zip(("room", "cabinet", "spot"), Location.tidy(
                    data["new_room"], data["new_cabinet"], data["new_spot"]), strict=True))
                key = tuple(value.lower() for value in where.values())
                place = made.get(key) or Location.objects.active().filter(
                    **{f"{name}__iexact": value for name, value in where.items()}).first()
                place = made[key] = place or services.save_entry(actor, Location, **where)
            amount = (amounts or {}).get(place.pk, otherwise) if self.only_places else data.get("quantity")
            if amount is None:
                if not serials or len(used) > 1:
                    raise ValidationError(f"Enter how many there are at {place}.")
                amount = serials
            rows.append((place, amount))
        return rows


def stock_formset(data=None, item=None, place=None, may_create=False, rows=None, only_places=False):
    """`place` is suggested for something new. `rows` is what was filled in before the form changed."""
    rows = rows or ([{"location": s.location_id, "quantity": s.quantity} for s in item.stock.all()] if item else [])
    if place and data is None:
        rows = [{"location": place.pk}]
    factory = forms.formset_factory(StockRowForm, formset=StockFormSet, extra=0 if rows else 1, can_delete=True,
                                    max_num=100, validate_max=True, absolute_max=120)
    return factory(data, prefix="stock", initial=rows, keep=[r["location"] for r in rows] if item else (),
                   may_create=may_create, only_places=only_places)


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
        fields = ["name", "tracking", "icon", "colour", "serial_numbers", *(f"need_{name}" for name in SharedForm.TYPED)]

    image = forms.FileField(label="Picture", required=False, widget=forms.FileInput(attrs={"accept": PICTURES}))
    remove_image = forms.BooleanField(label="Remove the picture and use the icon", required=False)
    icon = forms.CharField(initial="package")  # an icon's name, or logo:7 for a logo from a pack
    colour = forms.ChoiceField(choices=COLOURS, initial="slate")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.logo_id:
            self.initial["icon"] = f"logo:{self.instance.logo_id}"

    def clean(self):
        """Choosing an icon lets go of the logo. Choosing a logo keeps the icon, in case the pack is removed."""
        data = super().clean()
        chosen = data.pop("icon", "")
        data["logo"] = None
        if chosen.startswith("logo:"):
            data["logo"] = Logo.objects.filter(pk=_numeric(chosen[5:])).first()
        elif chosen in CATEGORY_ICONS:
            data["icon"] = chosen
        if not data["logo"] and "icon" not in data:
            self.add_error("icon", "Choose an icon or a logo.")
        return data


class GroupForm(forms.ModelForm):
    class Meta:
        model = Group
        fields = ["name", "description"]


class BulkGroupsForm(forms.Form):
    """Putting many things in groups at once, or taking them out."""

    add = GroupChoices(Group.objects.none(), label="Put them in", required=False)
    new_group = forms.CharField(label="New group", max_length=80, required=False)
    remove = GroupChoices(Group.objects.none(), label="Take them out of", required=False)

    def __init__(self, *args, actor, present=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["add"].queryset = Group.objects.active()
        self.fields["remove"].queryset = Group.objects.filter(pk__in=present)
        if not actor.can("catalogue.manage"):
            del self.fields["new_group"]


class SaveFilterForm(forms.Form):
    name = forms.CharField(max_length=SavedFilter._meta.get_field("name").max_length)


class LocationForm(forms.ModelForm):
    class Meta:
        model = Location
        fields = ["kind", "room", "cabinet", "spot"]
        widgets = {"room": forms.TextInput(attrs={"list": "rooms", "autocomplete": "off"}),
                   "cabinet": forms.TextInput(attrs={"list": "cabinets", "autocomplete": "off"})}


class DetailForm(forms.Form):
    id = forms.IntegerField(required=False, widget=forms.HiddenInput)
    label = forms.CharField(label="Name of the detail", max_length=40)
    kind = forms.ChoiceField(label="Kind", choices=CategoryField.Kind.choices)
    required = forms.BooleanField(label="Must be filled in", required=False)


def details_formset(data=None, category=None):
    initial = [{"id": f.pk, "label": f.label, "kind": f.kind, "required": f.required}
               for f in category.fields.all()] if category else []
    # After the upgrade a category can have the details of several object types.
    factory = forms.formset_factory(DetailForm, extra=0, can_delete=True, max_num=40, validate_max=True,
                                    absolute_max=60)
    return factory(data, prefix="own", initial=initial)


OTHER = "other"
REASONS = ["Daily work", "Repair", "Installation"]


class TakeForm(forms.Form):
    """Who gets it and what for. One tap each in the usual case, because typed answers become “asdf”."""

    who = forms.ChoiceField(label="Who is it for", choices=[("me", "Me"), (OTHER, "Somebody else")], initial="me",
                            widget=forms.RadioSelect)
    user = PersonChoice(label="Their name", required=False)
    person = forms.CharField(label="Not in the list? Type a name", max_length=120, required=False,
                             widget=forms.TextInput(attrs={"autocomplete": "off"}))
    back = forms.ChoiceField(label="Is it coming back?", required=False, widget=forms.RadioSelect,
                             choices=[("yes", "Yes"), ("no", "No")])
    why = forms.ChoiceField(label="What for", required=False, widget=forms.RadioSelect,
                            choices=[*((reason, reason) for reason in REASONS), (OTHER, "Other")])
    why_text = forms.CharField(label="In a few words", max_length=200, required=False)
    due = forms.DateField(label="Back by", required=False, widget=forms.DateInput(attrs={"type": "date"}))

    def __init__(self, *args, actor, for_others=False, **kwargs):
        super().__init__(*args, **kwargs)
        self.actor = actor
        self.fields["user"].queryset = User.objects.filter(is_active=True).exclude(pk=actor.user.pk)
        for name in ("user", "person", "back", "why", "why_text"):  # clean() asks for what applies
            self.fields[name].must = True
        if for_others:  # when somebody passes on what they have themselves
            del self.fields["who"]

    def clean(self):
        data = super().clean()
        if "who" in self.errors:
            return data
        if data.get("who") != "me":
            if data.get("user") and data.get("person"):
                self.add_error("person", "Choose somebody from the list or type a name, not both.")
            elif not data.get("user") and not data.get("person"):
                self.add_error("user", "Choose who it is for, or type a name.")
            if not data.get("back"):
                self.add_error("back", "Say whether it is coming back.")
        if data.get("why") == OTHER and not data.get("why_text"):
            self.add_error("why_text", "Say in a few words what it is for.")
        return data

    def details(self):
        """As the service wants them."""
        data = self.cleaned_data
        mine = data.get("who") == "me"
        return {"holder": self.actor.user if mine else data["user"], "person": "" if mine else data["person"],
                "reason": data["why_text"] if data["why"] == OTHER else data["why"], "due": data["due"],
                "for_good": not mine and data["back"] == "no"}


class ReturnForm(forms.Form):
    """Putting something back in another place, or only a part of it."""

    amount = forms.IntegerField(label="How many", min_value=1, widget=forms.NumberInput(attrs={"inputmode": "numeric"}))
    location = LocationOrNew(label="Where to")
    new_room = forms.CharField(label="Room", max_length=80, required=False, widget=forms.TextInput(
        attrs={"list": "rooms", "autocomplete": "off"}))
    new_cabinet = forms.CharField(label="Inside which cabinet, rack or shelf", max_length=80, required=False,
                                  widget=forms.TextInput(attrs={"list": "cabinets", "autocomplete": "off"}))
    new_spot = forms.CharField(label="Its own name", max_length=80, required=False)

    def __init__(self, *args, loan, **kwargs):
        kwargs.setdefault("initial", {"amount": loan.quantity, "location": loan.source_id})
        super().__init__(*args, **kwargs)
        self.fields["amount"].widget.attrs["max"] = loan.quantity
        self.fields["location"].choices = [*self.fields["location"].choices, (NEW, "+ New location")]
        self.fields["new_room"].must = True
        if loan.quantity == 1:
            del self.fields["amount"]

    def clean(self):
        data = super().clean()
        if data.get("location") == NEW and not data.get("new_room"):
            self.add_error("new_room", "Say which room it is.")
        return data

    def place(self, actor):
        data = self.cleaned_data
        if data["location"] != NEW:
            return data["location"]
        return services.place_for(actor, data["new_room"], data["new_cabinet"], data["new_spot"])


class NumberedForm(forms.Form):
    count = forms.IntegerField(label="How many", min_value=1, max_value=60, initial=10)
    kind = forms.ChoiceField(label="Of what", choices=[("box", "Boxes"), ("drawer", "Drawers"), ("shelf", "Shelves")])
    room = forms.CharField(label="Room they are in", max_length=80,
                           widget=forms.TextInput(attrs={"list": "rooms", "autocomplete": "off"}))
    cabinet = forms.CharField(label="Inside which cabinet, rack or shelf", max_length=80, required=False,
                              widget=forms.TextInput(attrs={"list": "cabinets", "autocomplete": "off"}))


class ImportForm(forms.Form):
    file = forms.FileField(label="CSV file", widget=forms.FileInput(attrs={"accept": ".csv,text/csv"}))
    create_missing = forms.BooleanField(label="Create what is missing, such as categories, locations and versions",
                                        required=False)

    def clean_file(self):
        upload = self.cleaned_data["file"]
        if upload.size > 5 * 1024 * 1024:
            raise forms.ValidationError("This file is larger than 5 MB. Split it into smaller files.")
        return read_text(upload.read())


class VersionForm(forms.Form):
    """One version of a model: what makes it different, and its own alert."""

    low_stock_at = forms.IntegerField(label="Warn at or below", min_value=0, max_value=MAX_QUANTITY, required=False,
                                      widget=forms.NumberInput(attrs={"inputmode": "numeric"}))
    alert = forms.ChoiceField(label="Low alert", required=False, choices=[
        ("", "As the model"), ("on", "On"), ("off", "Off")])

    def __init__(self, *args, product, actor, variant=None, **kwargs):
        alert = {None: "", True: "on", False: "off"}
        super().__init__(*args, initial={
            "low_stock_at": variant.low_stock_at, "alert": alert[variant.alert_on],
            **{value_name(own.label): variant.values.get(own.key, "") for own in product.own_attributes("version")},
        } if variant else None, **kwargs)
        self.variant, self.rows = variant, product.own_attributes("version")
        for own in self.rows:
            self.fields[value_name(own.label)] = value_field(own.label, own.kind, own.choices, must=True)
        self.locked = "alert" in product.locks and not actor.can("templates.manage")
        if self.locked:
            del self.fields["alert"]
        if self.locked or product.by_label:
            del self.fields["low_stock_at"]

    def value_fields(self):
        return [self[value_name(own.label)] for own in self.rows]

    def given(self):
        return {own.key: self.cleaned_data[value_name(own.label)] for own in self.rows}

    def alert_values(self):
        """What isn't asked stays as it is."""
        data, old = self.cleaned_data, self.variant
        return {"low_stock_at": data["low_stock_at"] if "low_stock_at" in self.fields else old and old.low_stock_at,
                "alert_on": {"on": True, "off": False}.get(data["alert"]) if "alert" in self.fields else old and old.alert_on}

    def explain(self, exc):
        if hasattr(exc, "error_dict"):
            names = {own.key: value_name(own.label) for own in self.rows}
            exc.error_dict = {names.get(name, name): errors for name, errors in exc.error_dict.items()}
        return exc
