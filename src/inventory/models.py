import uuid

from django.conf import settings
from django.contrib.postgres.indexes import GinIndex, OpClass
from django.core.validators import MinLengthValidator
from django.db import models
from django.db.models import F, Q, Sum, Value
from django.db.models.functions import Coalesce, Lower, Upper

from .icons import CATEGORY_ICONS

COLOURS = [("blue", "Blue"), ("sky", "Sky"), ("teal", "Teal"), ("green", "Green"), ("olive", "Olive"),
           ("amber", "Amber"), ("orange", "Orange"), ("red", "Red"), ("pink", "Pink"), ("purple", "Purple"),
           ("brown", "Brown"), ("slate", "Slate")]


def trigram(field):
    """An index that makes case-insensitive “contains” searches fast."""
    return GinIndex(OpClass(Upper(field), name="gin_trgm_ops"), name=f"item_{field}_trgm")


class ArchivableQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_archived=False)


class Category(models.Model):
    name = models.CharField(max_length=80)
    icon = models.CharField(max_length=40, default="package", choices=[(i, i) for i in CATEGORY_ICONS])
    colour = models.CharField(max_length=12, default="slate", choices=COLOURS)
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
    def with_totals(self):
        return self.annotate(total=Coalesce(Sum("stock__quantity"), Value(0)))

    def low_stock(self):
        return self.with_totals().filter(low_stock_at__isnull=False, total__lte=F("low_stock_at"))


class Item(models.Model):
    name = models.CharField(max_length=160, validators=[MinLengthValidator(2)])
    group = models.ForeignKey(Group, on_delete=models.PROTECT, related_name="items")
    description = models.TextField(blank=True, max_length=4000)
    unit = models.CharField("Unit", max_length=20, default="pcs")
    manufacturer = models.CharField("Manufacturer or brand", max_length=120, blank=True)
    model_number = models.CharField(max_length=120, blank=True)
    part_number = models.CharField(max_length=120, blank=True)
    serial_number = models.CharField(max_length=120, blank=True)
    notes = models.TextField(blank=True, max_length=4000)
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
                   trigram("serial_number"), models.Index(Lower("name"), name="item_name_sort")]

    def __str__(self):
        return self.name

    @property
    def category(self):
        return self.group.category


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


def attachment_path(instance, filename):
    # The original name is never used on disk, only shown in the interface.
    return f"attachments/{uuid.uuid4().hex}"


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
