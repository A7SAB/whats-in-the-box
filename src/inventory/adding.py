"""The page “Add item”. First somebody says what it is: something from the list, or something new. Then the page asks
only for what is always asked about that, where it is and how many. Everything else is folded away.

Nothing here is needed twice: the address or the form always says what was chosen, so it works without JavaScript.
"""
from dataclasses import dataclass

from django import forms
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Sum
from django.forms.utils import ErrorDict
from django.shortcuts import redirect, render
from django.utils.http import urlencode

from core.models import SiteSettings
from core.web import apply_errors, needs

from . import services, setups
from .forms import NEW, PICTURES, ItemForm, in_order, stock_formset, value_name
from .models import Attribute, Category, Group, Item, Location, Need, Product, Stock, Template
from .places import place_names

ANOTHER = "+"  # the last button of a row: type it yourself
MANY = 12  # with more values than this, a list to type in is quicker than buttons
SHOWN = 6  # kinds of one item in the list
MOST = 1000  # items in the list
COMMON = ["Length", "Color", "Size", "Connector", "Material"]


# --- What is it? ------------------------------------------------------------------

@dataclass
class What:
    category: Category | None = None
    product: Product | None = None  # something that is in the list already
    template: Template | None = None  # a ready-made start for something new
    name: str = ""
    new_category: bool = False
    is_ready: bool = False
    problem: str = ""


def _number(value):
    return int(value) if value and value.isascii() and value.isdigit() and len(value) < 10 else 0


def _has_identity(category):
    """Two things can have one name here, because the category wants to know the brand or number of each."""
    return any(category.rules[name] == Need.REQUIRED for name in ("manufacturer", "model_number", "part_number"))


def what_is_it(request):
    given = request.GET if request.method == "GET" else request.POST
    name = " ".join(given.get("name", "").replace("\0", "").split())[:160]
    product = Product.objects.filter(pk=_number(given.get("model")), category__is_archived=False) \
        .select_related("category", "usual_location").prefetch_related("attributes__attribute").first()
    if product:
        return What(product.category, product, name=product.name, is_ready=True)
    if given.get("category") == NEW and request.actor.can("catalogue.manage"):
        return What(name=name, new_category=True, is_ready=True)
    template = Template.objects.active().filter(pk=_number(given.get("template"))).select_related("category").first()
    category = Category.objects.active().filter(pk=_number(given.get("category"))).first()
    if template and template.category and not template.category.is_archived:
        category = template.category
    elif template and template.category:  # in an archived category
        template = None
    what = What(category, template=template, name=name)
    if category is None and request.method == "POST":
        what.problem = "Choose a category."
    if category is None or not (template or "start" in given or request.method == "POST"):
        return what
    # What somebody typed to find a template isn't the name of the new thing.
    looked_for = template and request.method == "GET" and name.casefold() in template.name.casefold()
    if template and (not name or looked_for):
        what.name = template.details.get("name") or template.name
        if template.category is None:  # “Filament” says what kind it is, and not which one, so that is asked
            what.name, what.is_ready = template.details.get("name", ""), True
            return what
    elif not name:
        what.problem = "Type what it is, or choose one below."
        return what
    same = [] if _has_identity(category) else list(Product.objects.filter(category=category, name__iexact=what.name)[:2])
    if len(same) > 1:
        what.problem = "You have more than one with this name. Choose one below."
        return what
    if same:
        return What(category, Product.objects.select_related("category", "usual_location").prefetch_related(
            "attributes__attribute").get(pk=same[0].pk), template, name=same[0].name, is_ready=True)
    what.is_ready = True
    return what


def amounts(products):
    """{product id: “1m: 3 · 2m: 5”}: how many there are of each kind."""
    found = {}
    rows = Stock.objects.filter(item__product__in=products, item__is_archived=False, item__owner_name="", quantity__gt=0) \
        .order_by().values_list("item__product", "item__variant__name").annotate(Sum("quantity"))
    for product, name, quantity in rows:
        found.setdefault(product, {})[name or ""] = quantity
    words = {}
    for product, kinds in found.items():
        if set(kinds) == {""}:
            continue
        parts = [f"{name}: {kinds[name]}" for name in in_order(filter(None, kinds))]
        parts += [f"Not known: {kinds['']}"] if "" in kinds else []
        words[product] = " · ".join(parts[:SHOWN]) + (f" and {len(parts) - SHOWN} more" if len(parts) > SHOWN else "")
    return words


def _choose(request, what, keep):
    """The first step: a category, and then what is in it already and what could be new."""
    have, new, ready, starts = [], [], [], []
    if what.category:
        products = list(Product.objects.current().filter(category=what.category).with_totals()[:MOST])
        used = set(Item.objects.active().filter(product__in=products).values_list("product", flat=True))
        words = amounts(products)
        for product in products:
            product.words = " ".join(filter(None, [product.manufacturer, product.model_number]))
            product.kinds = words.get(product.pk, "")
            (have if product.pk in used else new).append(product)
        known = {product.name.casefold() for product in products}
        for template in Template.objects.active().select_related("category"):
            template.words = " ".join(filter(None, map(template.details.get, ("manufacturer", "model_number"))))
            if template.category_id is None:
                template.about = setups.about(template)
                starts.append(template)
            elif template.category_id == what.category.pk and (
                    template.details.get("name") or template.name).casefold() not in known:
                ready.append(template)
    return render(request, "inventory/item_pick.html", {
        "what": what, "have": have, "new": new, "templates": ready, "starts": starts, "keep": keep,
        "keep_query": urlencode(keep), "nav": "catalogue", "categories": Category.objects.active(),
        "may_create": request.actor.can("catalogue.manage")})


# --- What to ask ------------------------------------------------------------------

@dataclass
class Ask:
    """One question. With `options` it is a row of buttons, and `other` is where to type something else."""

    field: forms.BoundField
    options: list
    other: forms.BoundField | None = None

    @property
    def chosen(self):
        return self.field.value() or ""


class DetailRow(forms.Form):
    """Something more to say, such as “Length”. A row without anything in it is ignored."""

    use_required_attribute = False
    label = forms.CharField(label="Detail", max_length=40, required=False, widget=forms.TextInput(
        attrs={"list": "detail-names", "autocomplete": "off", "placeholder": "For example Length"}))
    value = forms.CharField(label="Of the ones you are adding", max_length=200, required=False,
                            widget=forms.TextInput(attrs={"autocomplete": "off", "placeholder": "For example 1m"}))
    always = forms.BooleanField(required=False, initial=True)
    old = forms.CharField(max_length=200, required=False, widget=forms.TextInput(
        attrs={"autocomplete": "off", "placeholder": "Leave it empty if you don't know"}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.must = True


class DetailRows(forms.BaseFormSet):
    """`asked` are the names that the page asks for already. Without `may_name`, only known names can be used."""

    def __init__(self, *args, asked=(), may_name=True, with_value=True, **kwargs):
        self.asked, self.may_name, self.with_value = {name.casefold() for name in asked}, may_name, with_value
        super().__init__(*args, **kwargs)

    def add_fields(self, form, index):
        super().add_fields(form, index)
        if not self.with_value:
            del form.fields["value"]

    def clean(self):
        self.found, seen = [], set(self.asked)
        for form in self.forms:
            data = form.cleaned_data
            label, value, old = (" ".join((data.get(name) or "").split()) for name in ("label", "value", "old"))
            if not (label or value or old):
                continue
            known = setups.find_attribute(label) if label else None
            label = known.label if known else label
            if not label:
                form.add_error("label", "Say which detail this is, such as Length.")
            elif label.casefold() in seen:
                form.add_error("label", f"“{label}” is there already.")
            elif known is None and not self.may_name:
                form.add_error("label", "Your account can't add a new name. Choose one from the list.")
            if label and self.with_value and not value:
                form.add_error("value", f"Say the {setups.in_sentence(label)}.")
            if known and known.kind == Attribute.Kind.DATE:
                for name, text in (("value", value), ("old", old)):
                    try:
                        setups.clean_value(known, text)
                    except ValidationError as exc:
                        if name in form.fields:
                            form.add_error(name, exc)
            seen.add(label.casefold())
            self.found.append({"label": label, "value": value, "old": old, "always": bool(data.get("always"))})


def detail_rows(data=None, **kwargs):
    return forms.formset_factory(DetailRow, formset=DetailRows, extra=0, max_num=setups.MAX_ATTRIBUTES, validate_max=True,
                                 absolute_max=setups.MAX_ATTRIBUTES + 5)(data, prefix="more", **kwargs)


def detail_names():
    return list({name.casefold(): name for name in [*COMMON, *setups.known_labels()]}.values())


class AddForm(ItemForm):
    new_category = forms.CharField(label="Name of the new category", max_length=80, required=False)
    new_category_image = forms.FileField(label="Picture", required=False,
                                         widget=forms.FileInput(attrs={"accept": PICTURES}))
    new_category_tracking = forms.ChoiceField(label="How to follow things in it", required=False, initial="counted",
                                              choices=Category.Tracking.choices)
    serials = forms.CharField(label="Serial numbers", required=False, max_length=30_000,
                              widget=forms.Textarea(attrs={"rows": 1, "autocomplete": "off", "spellcheck": "false"}))
    kept = forms.ChoiceField(label="Where is it?", required=False, initial="owner", widget=forms.RadioSelect,
                             choices=[("owner", "With its owner"), ("place", "In a place here")])
    condition = forms.CharField(label="Condition", max_length=40, required=False)
    condition_own = forms.CharField(label="In your own words", max_length=40, required=False,
                                    widget=forms.TextInput(attrs={"autocomplete": "off"}))

    def __init__(self, data=None, files=None, *, what, actor, initial=None):
        self.what, self.chosen = what, what.product
        super().__init__(data, files, actor=actor, initial=initial)
        product = self.chosen
        setup = setups.setup_of(product) if product else setups.start_from(what.template)
        self._ask(setup, product)
        free = {part for part in setups.PARTS if part not in setup["locks"] or actor.can("templates.manage")}
        if product and not actor.can("items.edit"):
            free = set()
        self.may_detail, self.may_label = "attributes" in free, "conditions" in free and not self.by_label
        rules = what.category.rules if what.category else {}
        if product:
            self.serial_rule = product.serial_rule
        else:
            tracking = setup["tracking"] or (what.category.tracking if what.category else "pieces")
            self.serial_rule = Need.HIDDEN if tracking != "pieces" else Need.OPTIONAL if what.new_category or \
                not what.category.by_piece else what.category.serial_numbers
        asked = [] if product else [name for name in self.TYPED if rules.get(name) == Need.REQUIRED]
        gone = {"category", "photo", "unit", "usual_location", "new_group", *self.TYPED} - set(asked)
        gone |= {"low_stock_at"} if self.by_label or "alert" not in free else set()
        gone |= {"serials"} if self.serial_rule == Need.HIDDEN else set()
        if not what.new_category:
            gone |= {"new_category", "new_category_image", "new_category_tracking"}
        for name in gone:
            self.fields.pop(name, None)
        for name in ("new_category", "new_category_tracking", *asked):
            if name in self.fields:
                self.fields[name].must = True
        if "serials" in self.fields:
            self.fields["serials"].must = self.serial_rule == Need.REQUIRED
        self.asked = asked
        if "low_stock_at" in self.fields:
            self.initial["low_stock_at"] = setup["alert"]["at"]
            self.fields["low_stock_at"].label = "Warn when this many are left"
        self.buttons, self.others = {}, {}
        for row in setup["attributes"]:
            if value_name(row["label"]) in self.fields:
                self._offer(row)
        self._offer_conditions()

    def _detailed(self):
        """Only the details of the chosen category."""
        return [self.what.category] if self.what.category and self.what.category.fields.all() else []

    @property
    def by_label(self):
        return self.follow == Product.Follow.LABEL

    # --- Buttons for what was used before ---

    def _offer(self, row):
        name = value_name(row["label"])
        if row["kind"] == "yesno":
            self.buttons[name] = [("yes", "Yes"), ("no", "No")]
            return
        names = getattr(self.fields[name].widget, "names", [])
        if row["kind"] == "date" or not 0 < len(names) <= MANY:
            return
        self.buttons[name] = [(value, value) for value in names]
        self._other(name, row["label"])

    def _other(self, name, label):
        self.others[name] = other = f"o{name[1:]}"
        self.fields[other] = forms.CharField(label=f"Another {setups.in_sentence(label)}", max_length=200, required=False,
                                             widget=forms.TextInput(attrs={"autocomplete": "off"}))
        self.fields[other].must = True
        given = self.initial.get(name)
        if given and given not in dict(self.buttons[name]):
            self.initial[other], self.initial[name] = given, ANOTHER

    def _offer_conditions(self):
        labels = self.setup["conditions"]
        if self.by_label:
            self.buttons["condition"] = [(c["name"], c["name"]) for c in labels]
            self.initial.setdefault("condition", labels[0]["name"])
            self.fields["condition"].label = "How is it now?"
            return
        names = [c["name"] for c in labels if c["meaning"] != "none" and c["name"] != setups.UNMARKED]
        if self.may_label and (not labels or labels[0]["name"] == setups.UNMARKED):
            here = {name.casefold() for name in names}
            names = [name for name in setups.USUAL if name.casefold() not in here] + names
        self.buttons["condition"] = [(name, name) for name in names]
        if not self.may_label:
            del self.fields["condition_own"]
            if not names:
                del self.fields["condition"], self.buttons["condition"]

    def ask(self, name):
        other = "condition_own" if name == "condition" else self.others.get(name)
        return Ask(self[name], self.buttons.get(name, []), self[other] if other in self.fields else None)

    def _asks(self, must):
        names = [(value_name(row["label"]), row["required"]) for row in self.setup["attributes"]]
        names += [(f"x_{own.key}", own.required) for category in self.detailed for own in category.fields.all()]
        return [self.ask(name) for name, required in names if name in self.fields and required == must]

    def asks(self):
        """What is always asked."""
        return self._asks(True)

    def more_asks(self):
        return self._asks(False)

    def needed(self):
        return [self[name] for name in self.asked]

    def condition_ask(self):
        return self.ask("condition") if "condition" in self.fields else None

    def more_open(self):
        names = [ask.field.name for ask in self.more_asks()] + ["low_stock_at", "notes", "condition", "condition_own", "batch",
                                                                "expires"]
        return any(self[name].errors for name in names if name in self.fields) or bool(
            "serials" in self.fields and self.serial_rule != Need.REQUIRED and self["serials"].errors)

    def asked_labels(self):
        """Names that can't be added once more. One that is folded away can: that makes it a question."""
        return [row["label"] for row in self.setup["attributes"]
                if value_name(row["label"]) in self.fields and (row["required"] or not self.chosen)]

    # --- Checking ---

    def clean(self):
        data = forms.ModelForm.clean(self)
        self._clean_owner(data)
        for name, other in {**self.others, "condition": "condition_own"}.items():
            if name in self.fields and data.get(name, "") in ("", ANOTHER):
                data[name] = data.get(other, "")
        for row in self.setup["attributes"]:
            name = value_name(row["label"])
            if name not in self.fields or name in self.errors:
                continue
            try:
                data[name] = setups.clean_value(Attribute(label=row["label"], kind=row["kind"], choices=row["choices"]),
                                                data.get(name))
            except ValidationError as exc:
                self.add_error(name, exc)
                continue
            if row["required"] and not data[name]:
                self.add_error(name, f"Say the {setups.in_sentence(row['label'])}.")
        for name in self.asked:
            if not data.get(name) and name not in self.errors:
                self.add_error(name, f"Say the {setups.in_sentence(self.fields[name].label)}.")
        if self.what.new_category and not data.get("new_category") and "new_category" not in self.errors:
            self.add_error("new_category", "Give the new category a name.")
        if not self.chosen:
            self._need_name(data)
        if self.serial_rule == Need.REQUIRED and not data.get("serials") and "serials" not in self.errors:
            self.add_error("serials", f"“{self.what.category}” always needs the serial numbers. Enter one on each line.")
        return data

    def serial_list(self):
        return [line.strip() for line in self.cleaned_data.get("serials", "").splitlines() if line.strip()]

    def shared(self):
        """What is asked about something new. The template fills in the rest."""
        return {name: self.cleaned_data[name] for name in ("name", *self.asked)}

    def item_values(self):
        """The attributes that are the same for all, by their name."""
        return {row["label"]: self.cleaned_data[value_name(row["label"])] for row in self.setup["attributes"]
                if row["level"] == "item"}

    def is_none(self):
        """Somebody notes down that there is none of it."""
        chosen = self.cleaned_data.get("condition", "").casefold()
        gone = [c["name"].casefold() for c in self.setup["conditions"] if c["meaning"] == "none"]
        return self.by_label and chosen in gone


# --- The page ----------------------------------------------------------------------

def _quiet(form, *sets):
    """No complaints while somebody only adds a row."""
    for one in [form, *(row for rows in sets for row in rows.forms)]:
        one._errors, one.cleaned_data = ErrorDict(), {}
    for rows in sets:
        rows._errors, rows._non_form_errors = [ErrorDict() for _ in rows.forms], rows.error_class()


def _carry_over(data, what, actor):
    """Answers to the questions of a template, for something that turns out to be in the list already.

    What it doesn't ask itself becomes a detail of its own, so that nothing that was typed is lost and a 12m cable
    is never counted with the 2m ones. Returns why that isn't possible, or "".
    """
    product = what.product
    here = f"“{product}” is in your list already"
    if product.serial_rule == Need.HIDDEN and data.get("serials", "").strip():
        return f"{here}, without serial numbers. Give this one another name."
    if not product.batches and (data.get("batch", "").strip() or data.get("expires")):
        return f"{here}, without batches and expiry dates. Give this one another name."
    own = {a.label.casefold(): a for a in product.own_attributes()}
    n = _number(data.get("more-TOTAL_FORMS"))
    for row in setups.start_from(what.template)["attributes"]:
        name = value_name(row["label"])
        value = data.get(name, "").strip()
        value = data.get(f"o{name[1:]}", "").strip() if value in ("", ANOTHER) else value
        data[name], mine = value, own.get(row["label"].casefold())
        if not value or mine and (mine.level != "item" or value.casefold() in (mine.value.casefold(), mine.shown.casefold())):
            continue
        if not actor.can("items.edit") or "attributes" in product.locks and not actor.can("templates.manage"):
            return f"{here}, and its {setups.in_sentence(row['label'])} isn't {value}. Give this one another name."
        data.update({f"more-{n}-label": row["label"], f"more-{n}-value": value, f"more-{n}-always": "on"})
        n += 1
    data["more-TOTAL_FORMS"] = str(n)
    data.setdefault("more-INITIAL_FORMS", "0")
    return ""


def _likely_place(product):
    """Where more of it probably goes: its usual place, or where most of it is."""
    if product is None:
        return None
    if product.usual_location and not product.usual_location.is_archived:
        return product.usual_location
    row = Stock.objects.filter(item__product=product, item__is_archived=False, location__is_archived=False, quantity__gt=0) \
        .select_related("location").order_by("-quantity", "pk").first()
    return row and row.location


@needs("items.add")
def item_new(request):
    given = request.GET if request.method == "GET" else request.POST
    place = Location.objects.active().filter(pk=_number(given.get("place"))).first()
    group = Group.objects.active().filter(pk=_number(given.get("group"))).first()
    keep = {name: value for name, value in (("place", place and place.pk), ("group", group and group.pk),
                                            ("mine", "1" if given.get("mine") else "")) if value}
    what = what_is_it(request)
    if not what.is_ready:
        return _choose(request, what, keep)
    data = request.POST if request.method == "POST" else None
    if data is not None and what.product and what.template:
        data = data.copy()
        what.problem = _carry_over(data, what, request.actor)
        if what.problem:
            return _choose(request, what, keep)
    adding_row = data is not None and "detail" in data
    if adding_row:
        data = data.copy()
        n = min(_number(data.get("more-TOTAL_FORMS")), setups.MAX_ATTRIBUTES - 1)
        data["more-TOTAL_FORMS"], data[f"more-{n}-always"] = str(n + 1), "on"
    product = what.product
    initial = {"name": what.name, "owned": "me" if keep.get("mine") else "company",
               "kept": "place" if place else "owner", **(what.template.details if what.template
                                                                                      else {})}
    if what.template and not what.template.details.get("name"):
        initial["name"] = what.name
    if product and (version := product.variants.filter(pk=_number(given.get("version"))).first()):
        initial.update({value_name(own.label): own.show(version.values.get(own.key, "")) if own.kind == "choice"
                        else version.values.get(own.key, "") for own in product.own_attributes("version")})
    form = AddForm(data, request.FILES or None, what=what, actor=request.actor, initial=initial)
    form.group = group
    kept = _is_kept(data)
    serials = sum(bool(line.strip()) for line in (data or {}).get("serials", "").splitlines())
    stock = stock_formset(data, place=place or _likely_place(product), only_places=form.by_label, must=not kept,
                          serials=serials, may_create=request.actor.can("locations.manage"))
    has_rows = form.may_detail and data is not None and "more-TOTAL_FORMS" in data
    details = detail_rows(data if has_rows else None, asked=form.asked_labels(),
                          may_name=request.actor.can("catalogue.manage"))
    if adding_row:
        _quiet(form, stock, details)
    # All of them are checked, so every problem shows at once.
    elif data is not None and form.is_valid() & (kept or stock.is_valid()) & (not has_rows or details.is_valid()):
        try:
            product, items, amount = _add(request.actor, form, None if kept else stock, details.found if has_rows else [])
        except ValidationError as exc:
            apply_errors(form, exc)
        else:
            messages.success(request, _added(form, product, items, amount))
            # Somebody's own thing goes to its own page, because its label is there.
            one = len(items) == 1 and (items[0].is_personal or product.items.count() == 1)
            return redirect("item", items[0].pk) if one else redirect(
                "model", product.pk)
    total = Product.objects.with_totals().get(pk=what.product.pk).total if what.product else 0
    return render(request, "inventory/item_form.html", {
        "form": form, "what": what, "stock": stock, "details": details, "keep": keep, "keep_query": urlencode(keep),
        "nav": "catalogue", "total": total, "kinds": amounts([what.product]).get(what.product.pk, "") if what.product else "",
        "has_some": bool(what.product and what.product.items.active().exists()), "names": detail_names(),
        "adding_row": adding_row, "has_locations": Location.objects.active().exists(),
        "ask_name": what.new_category or bool(what.template), **place_names()})


def _is_kept(data):
    """Whether its owner keeps it, so that it needs no place. Without an answer, the place that was chosen says it."""
    if data is None or data.get("owned") not in ("me", "other"):
        return False
    return data["kept"] == "owner" if data.get("kept") else not data.get("stock-0-location")


@transaction.atomic
def _add(actor, form, stock, rows):
    """All or nothing: a mistake also undoes a category or location made along the way. Without `stock` its owner has it."""
    data, serials, product = form.cleaned_data, form.serial_list(), form.chosen
    places = stock.rows(actor, len(serials), otherwise=0 if form.is_none() else 1) if stock else []
    try:
        product, condition = _settle(actor, form, rows) if product else _start(actor, form, rows)
        extra = form.extra_values(product)
        given = form._own_values(product, "version")
        own = {a.label.casefold(): a for a in product.own_attributes()}
        for row in rows:
            attribute = own[row["label"].casefold()]
            (extra if attribute.level == "piece" else given)[attribute.key] = row["value"]
        variant = setups.version_for(actor, product, given) if product.own_attributes("version") else None
        unsorted = SiteSettings.load().unsorted_group_id
        groups = [group for group in data.get("groups") or [] if group.pk != unsorted]
        items = services.add_items(actor, product, stock=places, serials=serials, with_owner=not stock,
                                   groups=groups, notes=data["notes"],
                                   extra=extra, variant=variant, condition=condition, **form.batch_values(),
                                   **form.owner_values())
    except ValidationError as exc:
        raise form.explain(exc, product) from exc
    return product, items, sum(quantity for _, quantity in places) if stock else len(items)


def _with_answers(form, setup, more=()):
    """The setup with the warning and the condition that were chosen, and the id of that condition."""
    data = form.cleaned_data
    if "low_stock_at" in form.fields:
        setup = {**setup, "alert": {**setup["alert"], "at": data["low_stock_at"]}}
        if data["low_stock_at"] is not None and data["low_stock_at"] != form.initial.get("low_stock_at"):
            setup["alert"]["on"] = True
    name = data.get("condition", "")
    if not name:
        return setup, ""
    found = next((c["id"] for c in setup["conditions"] if c["name"].casefold() == name.casefold()), None)
    if found is None and not form.may_label:
        raise ValidationError({"condition": "Choose one of the condition labels."})
    return (setup, found) if found else setups.with_condition(setup, name)


def _settle(actor, form, rows):
    """Something that is in the list already, with what was added to it just now."""
    product = setups.add_details(actor, form.chosen, rows) if rows else form.chosen
    before = setups.setup_of(product)
    setup, condition = _with_answers(form, before)
    if setup != before:
        product = setups.change_setup(actor, product, setup, place=product.alert_place)
    return product, condition


def _start(actor, form, rows):
    """Something new, and its category if that is new as well."""
    data, category = form.cleaned_data, form.what.category
    if form.what.new_category:
        pieces = data.get("new_category_tracking") == Category.Tracking.PIECES
        try:
            category = services.save_entry(
                actor, Category, name=data["new_category"], image=data.get("new_category_image"),
                tracking=data.get("new_category_tracking") or Category.Tracking.COUNTED,
                serial_numbers="optional" if pieces else "hidden")
        except ValidationError as exc:
            raise ValidationError({"new_category": exc.messages}) from exc
    for row in rows:
        setups.make_room(actor, row["label"], row["value"])
    setup, condition = _with_answers(form, setups.with_details(setups.start_from(form.what.template), rows))
    return setups.create_product(actor, template=form.what.template, setup=setup, values=form.item_values(),
                                 category=category, **form.shared()), condition


def _added(form, product, items, amount):
    name = items[0].variant and f"{product}, {items[0].variant}" if items else product
    if form.by_label:
        return f"Added {name or product}."
    if items and items[0].is_personal:
        return f"Added {amount} × {name or product}, which belongs to {items[0].owned_by}. You can print a label for it now."
    total = Product.objects.with_totals().get(pk=product.pk).total
    return f"Added {amount} × {name or product}." + (f" You now have {total}." if total > amount else "")
