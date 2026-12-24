import secrets
import uuid
from datetime import date

from django.conf import settings
from django.contrib.postgres.indexes import GinIndex, OpClass
from django.core.validators import MinLengthValidator
from django.db import models
from django.db.models import F, Q, Sum, Value
from django.db.models.functions import Coalesce, Lower, Upper
from django.utils import timezone

from .icons import CATEGORY_ICONS

COLOURS = [("blue", "Blue"), ("sky", "Sky"), ("teal", "Teal"), ("green", "Green"), ("olive", "Olive"),
           ("amber", "Amber"), ("orange", "Orange"), ("red", "Red"), ("pink", "Pink"), ("purple", "Purple"),
           ("brown", "Brown"), ("slate", "Slate")]


def trigram(field):
    """An index that makes case-insensitive “contains” searches fast."""
    return GinIndex(OpClass(Upper(field), name="gin_trgm_ops"), name=f"item_{field}_trgm")


def attachment_path(instance, filename):
    # The original name is never used on disk, only shown in the interface.
    return f"attachments/{uuid.uuid4().hex}"


class ArchivableQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_archived=False)


class Need(models.TextChoices):
    HIDDEN = "hidden", "Don't ask"
    OPTIONAL = "optional", "Optional"
    REQUIRED = "required", "Must be filled in"


class ItemType(models.Model):
    """What kind of object an item is, and which details people must enter for it."""

    RULES = ["description", "manufacturer", "model_number", "part_number", "serial_number"]

    name = models.CharField(max_length=60)
    description = models.CharField("What it is for", max_length=200, blank=True)
    one_of_a_kind = models.BooleanField(
        "Always ask for a serial number, whatever the category says", default=False,
        help_text="Usually you set this on the category. Tick it only for objects that need one everywhere.")
    need_description = models.CharField("Description", max_length=10, choices=Need.choices, default=Need.OPTIONAL)
    need_manufacturer = models.CharField("Manufacturer or brand", max_length=10, choices=Need.choices,
                                         default=Need.OPTIONAL)
    need_model_number = models.CharField("Model number", max_length=10, choices=Need.choices, default=Need.OPTIONAL)
    need_part_number = models.CharField("Part number", max_length=10, choices=Need.choices, default=Need.OPTIONAL)
    need_serial_number = models.CharField("Serial number", max_length=10, choices=Need.choices, default=Need.OPTIONAL)
    is_archived = models.BooleanField(default=False)
    objects = ArchivableQuerySet.as_manager()

    class Meta:
        ordering = [Lower("name")]
        constraints = [models.UniqueConstraint(Lower("name"), name="itemtype_name_unique",
                                               violation_error_message="There is already a type with this name.")]

    def __str__(self):
        return self.name

    @property
    def rules(self):
        return {name: getattr(self, f"need_{name}") for name in self.RULES}


class TypeField(models.Model):
    """An extra detail that only this type has, such as “MAC address” or “Warranty until”."""

    class Kind(models.TextChoices):
        TEXT = "text", "Text"
        NUMBER = "number", "Number"
        DATE = "date", "Date"

    type = models.ForeignKey(ItemType, on_delete=models.CASCADE, related_name="fields")
    label = models.CharField(max_length=40)
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.TEXT)
    required = models.BooleanField(default=False)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        constraints = [models.UniqueConstraint("type", Lower("label"), name="typefield_label_unique",
                                               violation_error_message="This type already has a detail with this name.")]

    def __str__(self):
        return self.label

    @property
    def key(self):
        return str(self.pk)

    def show(self, value):
        """Dates are stored as 2027-03-31 and shown as 31 Mar 2027."""
        if self.kind == self.Kind.DATE and value:
            return f"{date.fromisoformat(value):%d %b %Y}"
        return value


class Category(models.Model):
    name = models.CharField(max_length=80)
    icon = models.CharField(max_length=40, default="package", choices=[(i, i) for i in CATEGORY_ICONS])
    colour = models.CharField(max_length=12, default="slate", choices=COLOURS)
    image = models.FileField(upload_to=attachment_path, blank=True)  # shown instead of the icon
    default_type = models.ForeignKey(ItemType, null=True, blank=True, on_delete=models.SET_NULL, related_name="+",
                                     verbose_name="Usual object type")
    serial_numbers = models.CharField("Serial numbers", max_length=10, default=Need.HIDDEN, choices=[
        (Need.HIDDEN, "Not needed"), (Need.OPTIONAL, "Optional"),
        (Need.REQUIRED, "Required: every piece has its own")])
    is_archived = models.BooleanField(default=False)
    objects = ArchivableQuerySet.as_manager()

    class Meta:
        ordering = [Lower("name")]
        verbose_name_plural = "categories"
        constraints = [models.UniqueConstraint(Lower("name"), name="category_name_unique",
                                               violation_error_message="There is already a category with this name.")]

    def __str__(self):
        return self.name


class Group(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="groups")
    name = models.CharField(max_length=80)
    is_archived = models.BooleanField(default=False)
    objects = ArchivableQuerySet.as_manager()

    class Meta:
        ordering = [Lower("category__name"), Lower("name")]
        constraints = [models.UniqueConstraint(
            "category", Lower("name"), name="group_name_unique",
            violation_error_message="This category already has a group with this name.")]

    def __str__(self):
        return f"{self.category.name} / {self.name}"


def new_code():
    """The part of a QR label that can't be guessed: about 50 random bits."""
    return "".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(10))


class Location(models.Model):
    """A room or cabinet, and optionally a spot inside it (“IT Storage Room”, “Shelf A2”).

    Boxes and drawers are locations too, so their contents are ordinary stock.
    The primary key doubles as the number printed on the QR label: it is never
    reused, so an old label can't start pointing at a different box.
    """

    class Kind(models.TextChoices):
        PLACE = "place", "Shelf or place"
        BOX = "box", "Box"
        DRAWER = "drawer", "Drawer"

    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.PLACE)
    room = models.CharField("Room or cabinet", max_length=80)
    spot = models.CharField("Shelf, drawer or bin", max_length=80, blank=True)
    # Only on the printed label. Knowing it is what lets someone look without signing in.
    code = models.CharField(max_length=12, unique=True, default=new_code, editable=False)
    checked_at = models.DateTimeField(null=True, blank=True, editable=False)
    checked_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT,
                                   related_name="+", editable=False)
    is_archived = models.BooleanField(default=False)
    objects = ArchivableQuerySet.as_manager()

    class Meta:
        ordering = [Lower("room"), Lower("spot")]
        constraints = [models.UniqueConstraint(Lower("room"), Lower("spot"), name="location_unique",
                                               violation_error_message="This location already exists.")]

    def __str__(self):
        return f"{self.room}, {self.spot}" if self.spot else self.room

    @property
    def number(self):
        return self.pk

    @property
    def short_name(self):
        return self.spot or self.room


class ItemQuerySet(ArchivableQuerySet):
    def one_of_a_kind(self):
        """Items tracked piece by piece, because their category or their type says so."""
        return self.filter(Q(group__category__serial_numbers=Need.REQUIRED) | Q(type__one_of_a_kind=True))

    def with_totals(self):
        return self.annotate(total=Coalesce(Sum("stock__quantity"), Value(0)))

    def low_stock(self):
        return self.with_totals().filter(low_stock_at__isnull=False, total__lte=F("low_stock_at"))


class Item(models.Model):
    name = models.CharField(max_length=160, validators=[MinLengthValidator(2)])
    group = models.ForeignKey(Group, on_delete=models.PROTECT, related_name="items")
    type = models.ForeignKey(ItemType, on_delete=models.PROTECT, related_name="items")
    description = models.TextField(blank=True, max_length=4000)
    unit = models.CharField("Unit", max_length=20, default="pcs")
    manufacturer = models.CharField("Manufacturer or brand", max_length=120, blank=True)
    model_number = models.CharField(max_length=120, blank=True)
    part_number = models.CharField(max_length=120, blank=True)
    serial_number = models.CharField(max_length=120, blank=True)
    notes = models.TextField(blank=True, max_length=4000)
    extra = models.JSONField(default=dict, blank=True, editable=False)  # {TypeField id: value}
    extra_text = models.TextField(blank=True, editable=False)  # the same values, for searching
    low_stock_at = models.PositiveIntegerField("Warn when stock falls to", null=True, blank=True)
    is_archived = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField("Date added", auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField("Last modified", auto_now=True, db_index=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT,
                                   related_name="+", editable=False)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT,
                                   related_name="+", editable=False)
    version = models.PositiveIntegerField(default=1)  # goes up with every change; catches conflicting edits
    objects = ItemQuerySet.as_manager()

    class Meta:
        ordering = [Lower("name"), "id"]
        indexes = [trigram("name"), trigram("manufacturer"), trigram("model_number"), trigram("part_number"),
                   trigram("serial_number"), trigram("extra_text"), models.Index(Lower("name"), name="item_name_sort")]

    def __str__(self):
        return self.name

    @property
    def category(self):
        return self.group.category

    @property
    def one_of_a_kind(self):
        return self.category.serial_numbers == Need.REQUIRED or self.type.one_of_a_kind

    def rules(self):
        """What must, may or needn't be filled in. The category decides about serial numbers."""
        rules = self.type.rules
        both = {rules["serial_number"], self.category.serial_numbers}
        if self.one_of_a_kind or Need.REQUIRED in both:
            rules["serial_number"] = Need.REQUIRED
        elif Need.HIDDEN in both:
            rules["serial_number"] = Need.HIDDEN
        return rules

    def extra_details(self):
        """[(TypeField, value)] for the details that are filled in."""
        return [(f, self.extra[f.key]) for f in self.type.fields.all() if self.extra.get(f.key)]

    def shown_details(self):
        return [(f, f.show(value)) for f, value in self.extra_details()]


class Stock(models.Model):
    """How many of an item are at one location. Zero is kept: it remembers the usual place."""

    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="stock")
    location = models.ForeignKey(Location, on_delete=models.PROTECT, related_name="stock")
    quantity = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = [Lower("location__room"), Lower("location__spot")]
        constraints = [
            models.UniqueConstraint(fields=["item", "location"], name="stock_once_per_location"),
            models.CheckConstraint(condition=Q(quantity__gte=0), name="stock_not_negative"),
        ]

    def __str__(self):
        return f"{self.quantity} at {self.location}"


class Attachment(models.Model):
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="attachments")
    file = models.FileField(upload_to=attachment_path)
    name = models.CharField(max_length=160)
    content_type = models.CharField(max_length=60)
    size = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT,
                                   related_name="+", editable=False)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.name

    @property
    def is_image(self):
        return self.content_type.startswith("image/")


class LoanQuerySet(models.QuerySet):
    def open(self):
        return self.filter(returned_at=None)


class Loan(models.Model):
    """Something handed to a person. While it is out it isn't counted as stock."""

    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="loans")
    quantity = models.PositiveIntegerField()
    person = models.CharField("Who has it", max_length=120)
    source = models.ForeignKey(Location, on_delete=models.PROTECT, related_name="+")
    due = models.DateField("Due back", null=True, blank=True)
    note = models.CharField(max_length=200, blank=True)
    lent_at = models.DateTimeField(auto_now_add=True)
    lent_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT,
                                related_name="+")
    returned_at = models.DateTimeField(null=True, blank=True)
    returned_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT,
                                    related_name="+")
    objects = LoanQuerySet.as_manager()

    class Meta:
        ordering = [F("due").asc(nulls_last=True), "lent_at"]
        constraints = [models.CheckConstraint(condition=Q(quantity__gt=0), name="loan_of_at_least_one")]
        indexes = [models.Index(fields=["item"], condition=Q(returned_at=None), name="loan_open_idx")]

    def __str__(self):
        return f"{self.quantity} × {self.item} to {self.person}"

    @property
    def is_overdue(self):
        return self.returned_at is None and self.due is not None and self.due < timezone.localdate()
