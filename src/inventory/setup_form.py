"""The editor for the settings of a model or a template: `SetupForm`, shown with inventory/setup_fields.html.

    form = SetupForm(request.POST or None, setup=setups.setup_of(product), actor=request.actor, locks=product.locks)
    if form.is_valid(): form.setup

Rows can be added, moved and removed without JavaScript. Those buttons send the form too: `is_valid` is false then,
without any errors, so a view shows the page again and nothing is lost. `quiet` keeps other forms on that page calm.
"""
from django import forms
from django.core.exceptions import NON_FIELD_ERRORS, ValidationError
from django.forms.utils import ErrorDict

from . import setups
from .models import COLOURS, Attribute, Location, Product, ProductAttribute

COLOUR_NAMES = dict(COLOURS)
MANY = 200  # rows that are read; clean_setup says how many are allowed
SUGGESTED = [("", "Suggested: can be changed for each model"), ("locked", "Locked: stays as it is here")]
FIELDS = {"tracking": ["tracking"], "comes_back": ["comes_back"], "alert": ["alert_on", "alert", "alert_scope"],
          "batches": ["batches", "expiry_days"], "check_days": ["check_days"]}


def _must(field):
    """Not marked as optional, although it may stay as it is."""
    field.must = True
    return field


def _number(label, most, **attrs):
    return forms.IntegerField(label=label, min_value=0, max_value=most, required=False,
                              widget=forms.NumberInput(attrs={"inputmode": "numeric", **attrs}))


def choices_as_text(choices, kind):
    """One on each line. The color is only written when the name doesn't say it already."""
    return "\n".join(f"{c['name']} = {COLOUR_NAMES[c['colour']].lower()}"
                     if c["colour"] and (kind != "colour" or c["name"].lower() != c["colour"]) else c["name"] for c in choices)


def choices_from_text(text, kind):
    found = []
    for line in text.splitlines():
        name, equals, colour = (part.strip() for part in line.rpartition("="))
        if equals and colour.lower() in COLOUR_NAMES:
            found.append({"name": name, "colour": colour.lower()})
        elif equals and kind == "colour":
            raise ValidationError(f"“{colour}” isn't one of the colors to show. "
                                  f"Use one of these: {', '.join(COLOUR_NAMES.values())}.")
        else:
            name = line.strip()
            found.append({"name": name, "colour": name.lower() if kind == "colour" and name.lower() in COLOUR_NAMES else ""})
    return setups.clean_choices(found)


class Row(forms.Form):
    """One line of a list. An empty new one is ignored."""

    NEW = {}
    use_required_attribute = False

    def __init__(self, data, *, editor, part, number, initial=None, locked=False):
        super().__init__(data, prefix=f"{editor.add_prefix(part)}-{number}", initial={**self.NEW, **(initial or {})},
                         empty_permitted=True, use_required_attribute=False)
        self.editor, self.part, self.number, self.locked = editor, part, number, locked
        if locked:
            for name, field in self.fields.items():
                field.disabled = name != "value"

    @property
    def order_name(self):
        return self.editor.add_prefix(self.part)

    @property
    def action_name(self):
        return self.editor.add_prefix("do")


class ConditionRow(Row):
    NEW = {"meaning": "fine", "counts": True}

    id = forms.CharField(required=False, widget=forms.HiddenInput)
    name = forms.CharField(label="Label", max_length=40)
    meaning = _must(forms.ChoiceField(label="It means", choices=list(setups.MEANINGS.items())))
    counts = forms.BooleanField(label="Counts for the low alert", required=False)
    stops = forms.BooleanField(label="Can't be taken while it has this label", required=False)


class AttributeRow(Row):
    NEW = {"kind": "", "level": "item"}

    label = forms.CharField(label="Name", max_length=40)
    # Empty is for who only chooses a name. Any other answer is what somebody wants, so it stays.
    kind = _must(forms.ChoiceField(label="Kind", required=False, choices=[
        ("", "Text, or as it is elsewhere"), *Attribute.Kind.choices]))
    level = _must(forms.ChoiceField(label="It is", choices=ProductAttribute.Level.choices))
    value = forms.CharField(label="Value", max_length=200, required=False)
    choices = forms.CharField(label="Choices", required=False, max_length=20000, widget=forms.Textarea(attrs={"rows": 4}))
    required = forms.BooleanField(label="Always ask this", required=False)
    warn_days = _number("Warn this many days before", 3650)

    def __init__(self, *args, editor, **kwargs):
        super().__init__(*args, editor=editor, **kwargs)
        self.fields["label"].widget.attrs.update({"list": editor.add_prefix("known"), "autocomplete": "off"})
        if editor.start_values is None:
            del self.fields["value"]
        else:
            self._value_widget(self["kind"].value())

    def _value_widget(self, kind):
        widget = self.fields["value"].widget
        if kind == "yesno":
            self.fields["value"].widget = forms.Select(choices=[("", "Not filled in"), ("yes", "Yes"), ("no", "No")])
        elif kind == "date":
            widget.input_type = "date"
        elif kind == "number":
            widget.attrs["inputmode"] = "decimal"
        elif kind in ("choice", "colour"):
            widget.attrs.update({"list": f"{self.prefix}-known", "autocomplete": "off"})

    def is_open(self):
        """Folded once it has a name, unless something in there is wrong."""
        return not self["label"].value() or bool(set(self.errors) - {"label", "value"})

    def about(self):
        if not self["label"].value():
            return "What it is"
        level = {"item": "The same for all", "version": "Can differ, each counted apart", "piece": "Different for each"}
        kind = dict(Attribute.Kind.choices).get(self["kind"].value(), "")
        return f"{level.get(self['level'].value(), 'What it is')}. {kind}"

    def suggestions(self):
        try:
            return [c["name"] for c in choices_from_text(self["choices"].value() or "", "")]
        except ValidationError:
            return []

    def clean(self):
        data = super().clean()
        label, known = data.get("label"), self.editor.library
        if not label:
            return data
        attribute = known.get(label.casefold())
        if attribute is None and not self.editor.may_create and not self.locked:
            self.add_error("label", "Your account can't add new attributes. Choose one from the list.")
        kind = data["kind"] = data.get("kind") or (attribute.kind if attribute else "text")
        try:
            data["choices"] = choices_from_text(data.get("choices", ""), kind) if kind in ("choice", "colour") else []
        except ValidationError as exc:
            self.add_error("choices", exc)
        else:
            if attribute and not data["choices"] and attribute.kind == kind:
                data["choices"] = attribute.choices
        return data


class SetupForm(forms.Form):
    """`locks` are the parts that a template has locked. Who manages templates may change those all the same.

    `values` ({label: value}) adds a field for the value of what is the same for all, and `with_place` one for the
    place that the alert is about. The answers are in `.values` and `.place`. `number_elsewhere` is for a page that asks
    for the number of the alert itself, and gives it as `number`.
    """

    use_required_attribute = False

    tracking = forms.ChoiceField(label="How do you want to keep track?", required=False, widget=forms.RadioSelect,
                                 choices=[("", "The same way as its category"), *Product.Follow.choices])
    alert_on = forms.BooleanField(label="Say when it runs low", required=False)
    alert = _must(_number("When this many are left, or fewer", setups.services.MAX_QUANTITY))
    alert_scope = _must(forms.ChoiceField(label="What to count", choices=Product.Scope.choices, required=False))
    alert_place = _must(forms.ModelChoiceField(Location.objects.none(), label="Which place", required=False,
                                               empty_label="Choose a location"))
    comes_back = _must(forms.ChoiceField(label="When somebody takes one", required=False, choices=[
        ("", "As usual: pieces come back, counted things are used up"), ("yes", "It comes back, such as a hammer"),
        ("no", "It is used up, such as a screw")]))
    batches = forms.BooleanField(label="Keep batches apart, each with its own expiry date", required=False)
    expiry_days = _number("Warn this many days before a batch expires", 3650)
    check_days = _number("Ask for a check when nobody looked for this many days", 3650)
    # The numbers of the rows, in the order in which they are on the page.
    conditions = forms.Field(required=False, widget=forms.MultipleHiddenInput)
    attributes = forms.Field(required=False, widget=forms.MultipleHiddenInput)

    ROWS = {"conditions": ConditionRow, "attributes": AttributeRow}

    def __init__(self, data=None, *, setup, actor, locks=(), with_locks=False, prefix="setup", values=None,
                 with_place=False, place=None, number_elsewhere=False, number=None):
        self.start, self.start_values, self.start_place = setups.clean_setup(setup), values, place
        self.locks, self.with_locks = list(locks), with_locks
        self.locked = set() if with_locks or actor.can("templates.manage") else set(locks)
        self.may_create = with_locks or actor.can("catalogue.manage")
        # Sent by a page without this editor: then nothing changes.
        self.is_left_out = data is not None and f"{prefix}-shown" not in data
        if self.is_left_out:
            data = None
        alert = self.start["alert"]
        super().__init__(data, prefix=prefix, use_required_attribute=False, initial={
            "tracking": self.start["tracking"], "alert_on": alert["on"], "alert": alert["at"], "alert_scope": alert["scope"],
            "alert_place": place and place.pk, "comes_back": {True: "yes", False: "no"}.get(self.start["comes_back"], ""),
            "batches": self.start["batches"], "expiry_days": self.start["expiry_days"], "check_days": self.start["check_days"]})
        if with_place:
            self.fields["alert_place"].queryset = Location.objects.active() | Location.objects.filter(pk=place and place.pk)
        else:
            del self.fields["alert_place"]
        self.number = alert["at"] if "alert" in self.locked else number
        if number_elsewhere:
            del self.fields["alert"]
        for part in self.locked & set(FIELDS):
            for name in FIELDS[part]:
                if name in self.fields:
                    self.fields[name].disabled = True
        if with_locks:
            for part in setups.PARTS:
                self.fields[f"lock_{part}"] = _must(forms.ChoiceField(
                    label="On new models", choices=SUGGESTED, required=False,
                    initial="locked" if part in self.start["locks"] else ""))
        if self.is_left_out:
            self.cleaned_data, self.setup = {}, {**self.start, "locks": self.start["locks"] or self.locks}
            self.place, self.values = place, {}
        self.place = place
        self.changed_part, self.focus_add = "", ""
        self.action = self.data.get(self.add_prefix("do"), "") if self.is_bound else ""
        self.condition_rows, self.attribute_rows = self._rows("conditions"), self._rows("attributes")

    # --- The lists ---

    def _rows(self, part):
        locked = part in self.locked
        if self.is_bound and not locked:
            numbers, focus = self._moved(part)
            fresh = focus if self.action == f"{part}:add" else None  # not in the data yet, so it starts as a new row
            rows = [self.ROWS[part](None if n == fresh else self.data, editor=self, part=part, number=n) for n in numbers]
            for row in rows:
                if row.number == focus:
                    row.fields["label" if part == "attributes" else "name"].widget.attrs["autofocus"] = True
                if self.action:
                    row._errors, row.cleaned_data = ErrorDict(), {}
            return rows
        return [self.ROWS[part](self.data if self.is_bound else None, editor=self, part=part, number=n, locked=locked,
                                initial=self._initial(part, row)) for n, row in enumerate(self.start[part])]

    def _initial(self, part, row):
        if part == "conditions":
            return row
        given = {label.casefold(): value for label, value in (self.start_values or {}).items()}
        return {**row, "choices": choices_as_text(row["choices"], row["kind"]), "value": given.get(row["label"].casefold(), "")}

    def _moved(self, part):
        """The numbers of the rows after pressing a button such as “conditions:up:2”, and the one to go to."""
        numbers = []
        for text in self.data.getlist(self.add_prefix(part))[:MANY]:
            if text.isascii() and text.isdigit() and len(text) < 6 and int(text) not in numbers:
                numbers.append(int(text))
        name, _, what = self.action.partition(":")
        if name != part:
            return numbers, None
        self.changed_part = part
        what, _, which = what.partition(":")
        if what == "add":
            numbers.append(max(numbers, default=-1) + 1)
            return numbers, numbers[-1]
        at = next((i for i, n in enumerate(numbers) if str(n) == which), None)
        if at is None:
            return numbers, None
        if what == "remove":
            del numbers[at]
            self.focus_add = part
            return numbers, None
        to = at + {"up": -1, "down": 1}.get(what, 0)
        if 0 <= to < len(numbers):
            numbers[at], numbers[to] = numbers[to], numbers[at]
        return numbers, int(which)

    def empty_condition(self):
        return ConditionRow(None, editor=self, part="conditions", number="__row__")

    def empty_attribute(self):
        return AttributeRow(None, editor=self, part="attributes", number="__row__")

    def known(self):
        return setups.known_labels()

    @property
    def library(self):
        """The attributes that exist, by name. Read once."""
        if not hasattr(self, "_library"):
            self._library = {a.label.casefold(): a for a in Attribute.objects.all()}
        return self._library

    # --- For the template ---

    def parts(self):
        """What to say about locks at each part."""
        return {part: {"locked": part in self.locked, "open_for_you": part in self.locks and part not in self.locked,
                       "choice": self[f"lock_{part}"] if self.with_locks else None} for part in setups.PARTS}

    def opened(self):
        """Which folded parts are open: what was just changed, what is wrong, and values to fill in."""
        rest = ("comes_back", "batches", "expiry_days", "check_days")
        return {"conditions": "conditions" in (self.changed_part, *self.errors),
                "attributes": "attributes" in (self.changed_part, *self.errors)
                or bool(self.start_values is not None and self.attribute_rows),
                "rest": any(name in self.errors for name in rest)}

    # --- Checking ---

    def is_valid(self):
        return not self.action and (self.is_left_out or super().is_valid())

    def full_clean(self):
        if self.action:
            self._errors, self.cleaned_data = ErrorDict(), {}
        else:
            super().full_clean()

    def quiet(self, *others):
        """No complaints about the rest of the page while somebody only adds or moves a row."""
        if self.action:
            for form in others:
                form._errors, form.cleaned_data = ErrorDict(), {}

    def clean(self):
        data = super().clean()
        self.place = data.get("alert_place", self.start_place)
        lists = {}
        for part, rows in (("conditions", self.condition_rows), ("attributes", self.attribute_rows)):
            wrong = [row for row in rows if not row.is_valid()]
            if wrong:
                self.add_error(part, "Something here isn't right yet. Look at the marked field.")
            lists[part] = [row.cleaned_data for row in rows if not row.errors and row.has_changed() or row.locked]
        lists = {part: self.start[part] if part in self.locked else rows for part, rows in lists.items()}
        self.values = {row.cleaned_data["label"]: row.cleaned_data.get("value", "") for row in self.attribute_rows
                       if self.start_values is not None and row.cleaned_data.get("level") == "item" and
                       row.cleaned_data.get("label")}
        locks = [part for part in setups.PARTS if data.get(f"lock_{part}")] if self.with_locks else self.locks
        raw = {**lists, "tracking": data.get("tracking", ""), "locks": locks,
               "alert": {"on": data.get("alert_on"), "at": data.get("alert") if "alert" in self.fields else self.number,
                         "scope": data.get("alert_scope")},
               "comes_back": {"yes": True, "no": False}.get(data.get("comes_back")),
               **{name: data.get(name) for name in ("batches", "expiry_days", "check_days")}}
        try:
            self.setup = setups.clean_setup(raw)
        except ValidationError as exc:
            self.take_errors(exc)
        else:
            alert = self.setup["alert"]
            if "alert_place" in self.fields and alert["scope"] == "place" and alert["at"] is not None and not self.place:
                self.add_error("alert_place", "Choose the place that the alert is about.")
        return data

    def take_errors(self, exc):
        """Show the errors of a service that are about these settings. Returns the others as one ValidationError, or nothing."""
        if not hasattr(exc, "error_dict"):
            return exc
        rest = {}
        for name, errors in exc.error_dict.items():
            row = next((r for r in self.attribute_rows if name == f"value:{self._label(r)}" and "value" in r.fields), None)
            if row:
                row.add_error("value", errors)
                self.add_error("attributes", "Something here isn't right yet. Look at the marked field.")
            elif name in self.fields and name != NON_FIELD_ERRORS:
                self.add_error(name, errors)
            else:
                rest[name] = errors
        return ValidationError(rest) if rest else None

    def _label(self, row):
        label = (row.cleaned_data or {}).get("label", "") if row.is_bound else row.initial.get("label", "")
        known = self.library.get(label.casefold())
        return known.label if known else label
