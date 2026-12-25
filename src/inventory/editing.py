"""The page “Edit” of an item: its name, which details are asked, and what there is of it, all in one place."""
from django import forms
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.forms.utils import ErrorDict
from django.shortcuts import get_object_or_404, redirect, render

from core.web import apply_errors, needs

from . import services, setups
from .adding import detail_names, detail_rows
from .forms import ProductForm, used_values, value_field
from .models import Item, Location, Product, ProductAttribute, Variant
from .places import natural

MAX_LINES = 60
Level = ProductAttribute.Level


class DetailsForm(forms.Form):
    """Which details are always asked, and the value of what is the same for all."""

    use_required_attribute = False

    def __init__(self, *args, product, locked=False, **kwargs):
        super().__init__(*args, prefix="d", **kwargs)
        self.rows = product.own_attributes()
        for own in self.rows:
            if own.level == Level.ITEM:
                self.fields[own.key] = value_field(f"{own.label}, the same for all", own.kind, own.choices, must=own.required)
                self.initial[own.key] = own.value
            else:
                self.fields[own.key] = forms.BooleanField(label=own.label, required=False, disabled=locked)
                self.initial[own.key] = own.required

    def ticks(self):
        return [self[own.key] for own in self.rows if own.level != Level.ITEM]

    def values(self):
        return [self[own.key] for own in self.rows if own.level == Level.ITEM]

    def shared(self):
        return {own.label: self.cleaned_data[own.key] for own in self.rows if own.level == Level.ITEM}

    def fit(self, setup):
        """The setup with what was ticked."""
        ticked = {own.label: self.cleaned_data[own.key] for own in self.rows if own.level != Level.ITEM}
        return {**setup, "attributes": [{**row, "required": ticked.get(row["label"], row["required"])}
                                        for row in setup["attributes"]]}


class LineForm(forms.Form):
    """One record: what is different about it, and where it is."""

    use_required_attribute = False
    version = forms.IntegerField(widget=forms.HiddenInput, required=False)

    def __init__(self, *args, item, used, places, counted, **kwargs):
        super().__init__(*args, prefix=f"i{item.pk}", **kwargs)
        self.item, self.splitting = item, item.product.own_attributes(Level.VERSION)
        label = item.condition_label
        self.condition = label["name"] if label and label["id"] != item.product.first_condition() else ""
        self.initial["version"] = item.version
        values = item.variant.values if item.variant else {}
        for own in self.splitting:
            self.fields[own.key] = value_field(own.label, own.kind, own.choices, used=used.get(own.key, ()),
                                               must=own.required and bool(values.get(own.key)))
            self.initial[own.key] = values.get(own.key, "")
        self.stock = list(item.stock.all()) if places is not None else []
        self.stock = [s for s in self.stock if s.quantity] or ([] if item.is_piece else self.stock[:1])
        for s in self.stock:
            here = [] if any(pk == s.location_id for pk, _ in places) else [(s.location_id, str(s.location))]
            self.fields[f"place{s.pk}"] = forms.TypedChoiceField(label="Location", choices=[*here, *places], coerce=int)
            self.initial[f"place{s.pk}"] = s.location_id
            if counted and not item.is_piece:
                self.fields[f"amount{s.pk}"] = forms.IntegerField(
                    label="Quantity", min_value=0, max_value=services.MAX_QUANTITY,
                    error_messages={"required": "Say how many.", "invalid": "Use a number, such as 3."},
                    widget=forms.NumberInput(attrs={"inputmode": "numeric"}))
                self.initial[f"amount{s.pk}"] = s.quantity

    def values(self):
        return [self[own.key] for own in self.splitting]

    def rows(self):
        return [(self[f"place{s.pk}"], self[f"amount{s.pk}"] if f"amount{s.pk}" in self.fields else None) for s in self.stock]

    def save(self, actor):
        changed = set(self.changed_data) - {"version"}
        if not changed:
            return
        item, data = self.item, self.cleaned_data
        if data["version"] is not None and Item.objects.get(pk=item.pk).version != data["version"]:
            raise ValidationError(f"Someone else changed “{item}” while you were editing it. "
                                  "Open it again to see their changes, then redo yours.", code="conflict")
        if changed & {own.key for own in self.splitting}:
            before = item.variant
            variant = setups.version_for(actor, item.product, {own.key: data[own.key] for own in self.splitting},
                                         before=before.values if before else {})
            services.set_variant(actor, item, variant)
            if before and before != variant:
                # Nothing is left of the old one, and nobody asked to keep an eye on it.
                Variant.objects.filter(pk=before.pk, items=None, low_stock_at=None, alert_on=None).delete()
        if any(name.startswith(("place", "amount")) for name in changed):
            locations = Location.objects.in_bulk([data[f"place{s.pk}"] for s in self.stock])
            amounts = {}
            for s in self.stock:
                place = locations[data[f"place{s.pk}"]]
                amounts[place] = amounts.get(place, 0) + data.get(f"amount{s.pk}", s.quantity)
            if item.product.by_label and not item.is_piece:
                amounts = {place: min(amount, 1) for place, amount in amounts.items()}
            services.update_item(actor, item, stock=list(amounts.items()))


@needs("items.edit")
def model_edit(request, pk):
    product = get_object_or_404(Product.objects.select_related("category").prefetch_related("attributes__attribute"), pk=pk)
    actor, data = request.actor, request.POST if request.method == "POST" else None
    heading, locked = str(product), "attributes" in product.locks and not actor.can("templates.manage")
    adding_row = data is not None and "detail" in data
    if adding_row:
        data = data.copy()
        n = data.get("more-TOTAL_FORMS", "")
        n = min(int(n) if n.isascii() and n.isdigit() and len(n) < 4 else 0, setups.MAX_ATTRIBUTES - 1)
        data["more-TOTAL_FORMS"], data[f"more-{n}-always"] = str(n + 1), "on"
    form = ProductForm(data, request.FILES or None, product=product)
    # A part that wasn't on the page when it was sent stays as it is.
    has_rows = data is not None and not locked and "more-TOTAL_FORMS" in data
    asked = DetailsForm(data if data is not None and "d-shown" in data else None, product=product, locked=locked)
    more = detail_rows(data if has_rows else None, asked=[own.label for own in product.own_attributes() if own.level != "item"],
                       may_name=actor.can("catalogue.manage"), with_value=False)
    items = product.items.active().with_product().select_related("product").prefetch_related("stock__location") \
        .order_by("variant__name", "number", "pk")
    if not actor.can("holders.manage"):
        items = items.filter(owner_name="")
    count = items.count()
    places = [(p.pk, str(p)) for p in Location.objects.active()] if actor.can("stock.update") else None
    used, lines = used_values(product), []
    for item in items[:MAX_LINES]:
        item.product = product
        sent = data if data is not None and f"i{item.pk}-version" in data else None
        lines.append(LineForm(sent, item=item, used=used, places=places, counted=not product.by_label))
    lines.sort(key=lambda line: natural(line.item.variant.name if line.item.variant else ""))
    if data is not None and not adding_row and all([
            form.is_valid(), *[one.is_valid() for one in [asked, *lines] if one.is_bound], not has_rows or more.is_valid()]):
        try:
            _save(actor, product, form, asked, more.found if has_rows else [], [one for one in lines if one.is_bound])
        except ValidationError as exc:
            names = {f"value:{own.label}": own.key for own in product.own_attributes()}
            if hasattr(exc, "error_dict") and set(exc.error_dict) & set(names):
                apply_errors(asked, ValidationError({names[k]: e for k, e in exc.error_dict.items() if k in names}))
                form.add_error(None, "Something isn't right yet. Look at the marked field.")
            else:
                apply_errors(form, exc)
        else:
            if has_rows and any(not row["old"] for row in more.found) and count:
                messages.success(request, "Saved. You can now fill in the new detail for what you have, below.")
                return redirect("model_edit", pk)
            messages.success(request, f"Saved {Product.objects.get(pk=pk)}.")
            return redirect("model", pk)
    if adding_row:
        for one in [form, asked, *more.forms, *lines]:
            one._errors, one.cleaned_data = ErrorDict(), {}
        more._errors, more._non_form_errors = [ErrorDict() for _ in more.forms], more.error_class()
    return render(request, "inventory/model_form.html", {
        "form": form, "asked": asked, "details": None if locked else more, "lines": lines, "left_out": count - len(lines),
        "product": product, "heading": heading, "nav": "catalogue", "names": detail_names(), "count": count,
        "adding_row": adding_row, "brands": Product.objects.exclude(manufacturer="").order_by("manufacturer").values_list(
            "manufacturer", flat=True).distinct()[:300]})


@transaction.atomic
def _save(actor, product, form, asked, rows, lines):
    services.update_product(
        actor, product, expected_version=form.cleaned_data["version"], image=form.cleaned_data["photo"],
        remove_image=form.cleaned_data.get("remove_photo", False), **form.shared_values())
    product = services._lock_product(product)
    if asked.is_bound and asked.changed_data:
        product = setups.change_setup(actor, product, asked.fit(setups.setup_of(product)), place=product.alert_place,
                                      values=asked.shared())
    for line in lines:
        line.save(actor)
    if rows:  # last, so that it is also filled in for the lines that were changed
        setups.add_details(actor, product, rows)
