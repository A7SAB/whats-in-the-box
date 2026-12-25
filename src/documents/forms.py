from django import forms
from django.utils import timezone

from . import paper, reports


class ReportForm(forms.Form):
    title = forms.CharField(max_length=100)
    details = forms.MultipleChoiceField(label="Details to include", required=False, widget=forms.CheckboxSelectMultiple,
                                        choices=[(key, label) for key, label, _ in reports.DETAILS])
    group_by = forms.ChoiceField(label="Group by", choices=reports.GROUPINGS)
    layout = forms.ChoiceField(label="Layout", choices=[("table", "Table"), ("cards", "One block per item")])
    orientation = forms.ChoiceField(label="Paper", choices=[
        ("auto", "A4, best fit"), ("portrait", "A4 upright"), ("landscape", "A4 sideways")])
    about = forms.BooleanField(label="Site name, totals, who made it and when", required=False)
    tick_boxes = forms.BooleanField(label="Empty tick box beside every item, for checking by hand", required=False)
    signature = forms.BooleanField(label="Lines for name, signature and date at the end", required=False)
    message = forms.CharField(label="Text under the title", max_length=600, required=False,
                              widget=forms.Textarea(attrs={"rows": 2}))

    @staticmethod
    def defaults():
        return {"title": f"Inventory report {timezone.localdate():%d %B %Y}", "group_by": "category", "layout": "table",
                "orientation": "auto", "about": False, "tick_boxes": False, "signature": False, "message": "",
                "details": [key for key, _, on in reports.DETAILS if on]}


class HoldersForm(forms.Form):
    title = forms.CharField(max_length=100)
    show = forms.ChoiceField(label="What to list", choices=reports.SHOWN)
    group_by = forms.ChoiceField(label="Group by", choices=reports.HOLDER_GROUPS)
    signature = forms.BooleanField(label="Lines for name, signature and date at the end", required=False)

    @staticmethod
    def defaults():
        return {"title": f"Who has what, {timezone.localdate():%d %B %Y}", "show": "use", "group_by": "person",
                "signature": False}


class LabelForm(forms.Form):
    shape = forms.ChoiceField(label="Shape", choices=[
        ("fixed", "Every label the same size"), ("strip", "Shelf strip, as long as its text needs")],
        widget=forms.RadioSelect)
    strip_height = forms.DecimalField(label="Height of the strip in mm", min_value=paper.MIN_STRIP_PLAIN,
                                      max_value=paper.MAX_STRIP, max_digits=4, decimal_places=1, required=False,
                                      widget=forms.NumberInput(attrs={"step": "1"}))
    strip_width = forms.DecimalField(label="At least this long, in mm", min_value=0, max_value=paper.MAX_WIDTH,
                                     max_digits=4, decimal_places=1, required=False,
                                     widget=forms.NumberInput(attrs={"step": "1"}))
    code = forms.BooleanField(label="QR code", required=False)
    width = forms.DecimalField(label="Width in mm", min_value=paper.MIN_WIDTH, max_value=paper.MAX_WIDTH,
                               max_digits=4, decimal_places=1, widget=forms.NumberInput(attrs={"step": "1"}))
    height = forms.DecimalField(label="Height in mm", min_value=paper.MIN_HEIGHT, max_value=paper.MAX_HEIGHT,
                                max_digits=4, decimal_places=1, widget=forms.NumberInput(attrs={"step": "1"}))
    show = forms.MultipleChoiceField(label="Print on the label", required=False, widget=forms.CheckboxSelectMultiple,
                                     choices=[("number", "Box number"), ("serial", "Serial number"),
                                              ("model", "Brand and model"), ("place", "Room or location"),
                                              ("owner", "Owner, on personal things"),
                                              ("batch", "Batch and expiry date"), ("condition", "Condition"),
                                              ("category", "Category"), ("site", "Site name")])
    copies = forms.IntegerField(label="Copies of each", min_value=1, max_value=20)
    skip = forms.IntegerField(label="Labels already used on the first sheet", min_value=0, max_value=100)
    cut_lines = forms.BooleanField(label="Cutting lines", required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["strip_height"].must = True  # for a strip; clean() asks for it

    @staticmethod
    def defaults():
        return {"shape": "fixed", "strip_height": 20, "strip_width": None, "code": True, "width": 95,
                "height": 55, "show": ["number", "serial", "batch", "model", "place"],
                "copies": 1, "skip": 0, "cut_lines": True}

    def clean(self):
        data = super().clean()
        if data.get("shape") == "strip" and not self.errors:
            if not data.get("strip_height"):
                self.add_error("strip_height", "Enter the height of the strip.")
            elif data["code"] and data["strip_height"] < paper.MIN_STRIP:
                self.add_error("strip_height", f"With a QR code it must be at least {paper.MIN_STRIP} mm, or phones "
                                               "can't read it. Turn the code off for a narrower strip.")
        return data


class EmailForm(forms.Form):
    to = forms.CharField(label="To", max_length=1000, widget=forms.TextInput(attrs={
        "inputmode": "email", "autocapitalize": "none", "placeholder": "name@example.com, another@example.com"}))
    subject = forms.CharField(max_length=150)
    body = forms.CharField(label="Message", max_length=4000, widget=forms.Textarea(attrs={"rows": 4}))
