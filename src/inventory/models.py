import secrets
import uuid
from datetime import date, timedelta

from django.conf import settings
from django.contrib.postgres.indexes import GinIndex, OpClass
from django.core.validators import MinLengthValidator
from django.db import models
from django.db.models import Exists, F, OuterRef, Q, Subquery, Sum, Value
from django.db.models.functions import Coalesce, Lower, Upper
from django.utils import timezone

from .icons import CATEGORY_ICONS

COLOURS = [("blue", "Blue"), ("sky", "Sky"), ("teal", "Teal"), ("green", "Green"), ("olive", "Olive"),
           ("amber", "Amber"), ("orange", "Orange"), ("red", "Red"), ("pink", "Pink"), ("purple", "Purple"),
           ("brown", "Brown"), ("slate", "Slate")]


def trigram(table, field):
    """An index that makes case-insensitive “contains” searches fast."""
    return GinIndex(OpClass(Upper(field), name="gin_trgm_ops"), name=f"{table}_{field}_trgm")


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


class Pack(models.Model):
    """A pack that somebody added: logos, and lists to start from. The ones that come with the app are files."""

    slug = models.SlugField(max_length=60, unique=True)
    name = models.CharField(max_length=80)
    content = models.JSONField(default=dict)  # the cleaned pack, as described in wiki/reference/pack-format.md
    added_at = models.DateTimeField(default=timezone.now, editable=False)
    added_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT,
                                 related_name="+", editable=False)

    class Meta:
        ordering = [Lower("name")]

    def __str__(self):
        return self.name


class Logo(models.Model):
    """A picture in a pack, for categories. It never changes: a newer version of a pack brings a new one."""

    pack = models.ForeignKey(Pack, on_delete=models.CASCADE, related_name="logos")
    key = models.SlugField(max_length=60)
    name = models.CharField(max_length=80)
    image = models.FileField(upload_to=attachment_path)

    class Meta:
        ordering = [Lower("name"), "id"]
        constraints = [models.UniqueConstraint(fields=["pack", "key"], name="logo_key_once")]

    def __str__(self):
        return self.name


class Category(models.Model):
    """The top level. It says what people are asked for, and whether things are followed piece by piece."""

    class Tracking(models.TextChoices):
        PIECES = "pieces", "Piece by piece, such as switches and laptops"
        COUNTED = "counted", "Only counted, such as cables and pens"

    RULES = ["description", "manufacturer", "model_number", "part_number", "serial_number"]

    name = models.CharField(max_length=80)
    icon = models.CharField(max_length=40, default="package", choices=[(i, i) for i in CATEGORY_ICONS])
    colour = models.CharField(max_length=12, default="slate", choices=COLOURS)
    # Shown instead of the icon. A picture of its own goes before a logo from a pack.
    logo = models.ForeignKey(Logo, null=True, blank=True, on_delete=models.SET_NULL, related_name="categories")
    image = models.FileField(upload_to=attachment_path, blank=True)
    tracking = models.CharField("How things are followed", max_length=10, choices=Tracking.choices,
                                default=Tracking.COUNTED)
    serial_numbers = models.CharField("Serial numbers", max_length=10, default=Need.HIDDEN, choices=[
        (Need.HIDDEN, "Don't ask"), (Need.OPTIONAL, "Optional"), (Need.REQUIRED, "Must be filled in")])
    need_description = models.CharField("Description", max_length=10, choices=Need.choices, default=Need.OPTIONAL)
    need_manufacturer = models.CharField("Brand", max_length=10, choices=Need.choices, default=Need.OPTIONAL)
    need_model_number = models.CharField("Model number", max_length=10, choices=Need.choices, default=Need.OPTIONAL)
    need_part_number = models.CharField("Part number", max_length=10, choices=Need.choices, default=Need.OPTIONAL)
    is_archived = models.BooleanField(default=False)
    objects = ArchivableQuerySet.as_manager()

    class Meta:
        verbose_name_plural = "categories"
        ordering = [Lower("name")]
        constraints = [models.UniqueConstraint(Lower("name"), name="category_name_unique",
                                               violation_error_message="There is already a category with this name.")]

    def __str__(self):
        return self.name

    @property
    def by_piece(self):
        return self.tracking == self.Tracking.PIECES

    @property
    def rules(self):
        return {name: self.serial_numbers if name == "serial_number" else getattr(self, f"need_{name}")
                for name in self.RULES}


class CategoryField(models.Model):
    """An extra detail of every piece in one category, such as “MAC address” or “Warranty until”."""

    class Kind(models.TextChoices):
        TEXT = "text", "Text"
        NUMBER = "number", "Number"
        DATE = "date", "Date"

    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="fields")
    label = models.CharField(max_length=40)
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.TEXT)
    required = models.BooleanField(default=False)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        constraints = [models.UniqueConstraint(
            "category", Lower("label"), name="categoryfield_label_unique",
            violation_error_message="This category already has a detail with this name.")]

    def __str__(self):
        return self.label

    @property
    def key(self):
        return str(self.pk)

    def show(self, value):
        """Dates are stored as 2027-03-31 and shown as 31 Mar 2027."""
        if self.kind == self.Kind.DATE and value:
            try:
                return f"{date.fromisoformat(value):%d %b %Y}"
            except ValueError:  # typed before the detail became a date
                return value
        return value


class Group(models.Model):
    """A free collection, such as “Spares” or “New branch kit”. It can hold things from any category."""

    name = models.CharField(max_length=170)
    description = models.CharField("What it is for", max_length=200, blank=True)
    is_archived = models.BooleanField(default=False)
    objects = ArchivableQuerySet.as_manager()

    class Meta:
        ordering = [Lower("name")]
        constraints = [models.UniqueConstraint(Lower("name"), name="group_name_only_once",
                                               violation_error_message="There is already a group with this name.")]

    def __str__(self):
        return self.name


def new_code():
    """The part of a QR label that can't be guessed: about 50 random bits."""
    return "".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(10))


class Location(models.Model):
    """A place, from large to small: a room, a cabinet or rack in it, and a spot in that.

    “Server Room”, “Cabinet 2”, “Drawer 3”. Only the room is needed. `cabinet` is what
    the spot is in, so it is only filled in when there is a spot: a cabinet itself is a
    spot in a room, like “IT Storage Room”, “Shelf A2”. `tidy` takes care of that.

    Boxes and drawers are locations too, so their contents are ordinary stock.
    The primary key doubles as the number printed on the QR label: it is never
    reused, so an old label can't start pointing at a different box.
    """

    class Kind(models.TextChoices):
        PLACE = "place", "Room or other place"
        CABINET = "cabinet", "Cabinet"
        SHELF = "shelf", "Shelf"
        BOX = "box", "Box"
        DRAWER = "drawer", "Drawer"

    kind = models.CharField("What is it", max_length=10, choices=Kind.choices, default=Kind.PLACE)
    room = models.CharField("Room", max_length=80)
    cabinet = models.CharField("Inside which cabinet, rack or shelf", max_length=80, blank=True)
    spot = models.CharField("Its own name", max_length=80, blank=True)
    # Only on the printed label. Knowing it is what lets someone look without signing in.
    code = models.CharField(max_length=12, unique=True, default=new_code, editable=False)
    checked_at = models.DateTimeField(null=True, blank=True, editable=False)
    checked_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT,
                                   related_name="+", editable=False)
    is_archived = models.BooleanField(default=False)
    objects = ArchivableQuerySet.as_manager()

    class Meta:
        ordering = [Lower("room"), Lower("cabinet"), Lower("spot")]
        constraints = [models.UniqueConstraint(Lower("room"), Lower("cabinet"), Lower("spot"), name="location_unique",
                                               violation_error_message="This location already exists.")]

    def __str__(self):
        return ", ".join(self.path)

    @staticmethod
    def tidy(room, cabinet, spot):
        """“Room, Cabinet 2, nothing” is the cabinet itself, which is a spot in the room."""
        return (room, cabinet, spot) if spot else (room, "", cabinet)

    @property
    def number(self):
        return self.pk

    @property
    def short_name(self):
        return self.path[-1]

    @property
    def path(self):
        """The filled-in levels, from large to small."""
        return [part for part in (self.room, self.cabinet, self.spot) if part]

    @property
    def inside(self):
        """Where the last level is: “Server Room, Cabinet 2”. Empty for a room."""
        return ", ".join(self.path[:-1])

    @property
    def within_room(self):
        return ", ".join(self.path[1:])


class ProductQuerySet(models.QuerySet):
    def with_totals(self):
        """`total` counts what is in stock, without archived pieces and without what belongs to a person."""
        stock = Stock.objects.filter(item__product=OuterRef("pk"), item__is_archived=False, item__owner_name="").order_by() \
            .values("item__product").annotate(n=Sum("quantity")).values("n")
        return self.annotate(total=Coalesce(Subquery(stock), Value(0)))

    def current(self):
        """Not the ones whose every piece is archived."""
        items = Item.objects.filter(product=OuterRef("pk"))
        return self.filter(Exists(items.active()) | ~Exists(items))

    def listed(self):
        """What the lists show: also not the ones whose every piece was given out for good."""
        items = Item.objects.filter(product=OuterRef("pk"))
        return self.filter(Exists(items.listed()) | ~Exists(items))

    def low_stock(self):
        return self.current().with_totals().filter(low_stock_at__isnull=False, total__lte=F("low_stock_at"))


class Product(models.Model):
    """A model: what identical things have in common. “FortiGate 40F” is one, however many there are.

    It is called “model” everywhere people can see it. In the code that word already
    means a database table.
    """

    # Two models with all of these the same would be one. The unit is part of it,
    # because boxes and single sheets can't be added up.
    IDENTITY = ["name", "manufacturer", "model_number", "part_number", "unit"]

    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    name = models.CharField(max_length=160, validators=[MinLengthValidator(2)])
    manufacturer = models.CharField("Brand", max_length=120, blank=True)
    model_number = models.CharField(max_length=120, blank=True)
    part_number = models.CharField(max_length=120, blank=True)
    unit = models.CharField("Unit", max_length=20, default="pcs", blank=True)
    description = models.TextField(blank=True, max_length=4000)
    image = models.FileField(upload_to=attachment_path, blank=True)
    usual_location = models.ForeignKey(Location, null=True, blank=True, on_delete=models.SET_NULL, related_name="+",
                                       verbose_name="Usual location")
    low_stock_at = models.PositiveIntegerField("Warn when the total is at or below", null=True, blank=True)
    # The number that the next piece gets. It only goes up, so #2 never becomes another piece.
    next_number = models.PositiveIntegerField(default=1, editable=False)
    created_at = models.DateTimeField(default=timezone.now, editable=False)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT,
                                   related_name="+", editable=False)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT,
                                   related_name="+", editable=False)
    version = models.PositiveIntegerField(default=1)  # goes up with every change; catches conflicting edits
    objects = ProductQuerySet.as_manager()

    class Meta:
        verbose_name = "model"
        ordering = [Lower("name"), "id"]
        constraints = [models.UniqueConstraint(
            "category", Lower("name"), Lower("manufacturer"), Lower("model_number"), Lower("part_number"), Lower("unit"),
            name="product_once", violation_error_message="There is already a model with exactly these details.")]
        indexes = [*(trigram("product", f) for f in ("name", "manufacturer", "model_number", "part_number")),
                   models.Index(Lower("name"), name="product_name_sort")]

    def __str__(self):
        return self.name


class ItemQuerySet(ArchivableQuerySet):
    def pieces(self):
        return self.exclude(number=None)

    def given_out(self):
        """Handed over for good, with nothing left here and nothing expected back."""
        loans = Loan.objects.open().filter(item=OuterRef("pk"))
        return self.filter(Exists(loans.filter(for_good=True)), ~Exists(loans.filter(for_good=False)),
                           ~Exists(Stock.objects.filter(item=OuterRef("pk"), quantity__gt=0)))

    def listed(self):
        return self.active().exclude(pk__in=Item.objects.given_out().order_by().values("pk"))

    def with_product(self):
        return self.select_related("product__category", "owner")

    def with_totals(self):
        return self.annotate(total=Coalesce(Sum("stock__quantity"), Value(0)))


def _from_product(name):
    return property(lambda self: getattr(self.product, name))


class Item(models.Model):
    """What is really there: one piece with a number of its own, or a counted amount of a model.

    The primary key is in printed labels (/i/12-XXXXXXXXXX), so it never changes.
    """

    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="items", verbose_name="Model")
    # #1, #2 and so on within the model. Empty for a counted amount.
    number = models.PositiveIntegerField(null=True, blank=True, editable=False)
    serial_number = models.CharField(max_length=120, blank=True)
    groups = models.ManyToManyField(Group, blank=True, related_name="items")
    description = models.TextField("About this one", blank=True, max_length=4000)
    notes = models.TextField(blank=True, max_length=4000)
    extra = models.JSONField(default=dict, blank=True, editable=False)  # {CategoryField id: value}
    extra_text = models.TextField(blank=True, editable=False)  # the same values, for searching
    # A personal thing: it isn't the company's, so it doesn't count as stock. The name is always
    # filled in then; `owner` as well when that person has an account.
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT,
                              related_name="owned_items", editable=False)
    owner_name = models.CharField("Owned by", max_length=120, blank=True, editable=False)
    # Only on the printed label, as for a location.
    code = models.CharField(max_length=12, unique=True, default=new_code, editable=False)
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
        ordering = [Lower("product__name"), "number", "id"]
        constraints = [models.UniqueConstraint(fields=["product", "number"], name="piece_number_once")]
        indexes = [trigram("item", "serial_number"), trigram("item", "extra_text")]

    # Shared by every piece, so kept once, in the model.
    name, unit, category = _from_product("name"), _from_product("unit"), _from_product("category")
    manufacturer, model_number = _from_product("manufacturer"), _from_product("model_number")
    part_number, low_stock_at = _from_product("part_number"), _from_product("low_stock_at")

    def __str__(self):
        return f"{self.product.name} #{self.number}" if self.is_piece else self.product.name

    @property
    def is_piece(self):
        return self.number is not None

    @property
    def is_consumable(self):
        """Used up when taken, such as cables and pens. Anything else is expected back, and so is what is somebody's own."""
        return not self.is_piece and not self.category.by_piece and not self.is_personal

    @property
    def is_personal(self):
        return bool(self.owner_name)

    @property
    def owned_by(self):
        return self.owner.display_name if self.owner_id else self.owner_name

    def extra_details(self):
        """[(CategoryField, value)] for the details that are filled in."""
        return [(f, self.extra[f.key]) for f in self.category.fields.all() if self.extra.get(f.key)]

    def shown_details(self):
        return [(f, f.show(value)) for f, value in self.extra_details()]


class Stock(models.Model):
    """How many of an item are at one location. Zero is kept: it remembers the usual place."""

    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="stock")
    location = models.ForeignKey(Location, on_delete=models.PROTECT, related_name="stock")
    quantity = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = [Lower("location__room"), Lower("location__cabinet"), Lower("location__spot")]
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


LONG = timedelta(days=30)  # after this somebody should ask whether it is still needed


class LoanQuerySet(models.QuerySet):
    def open(self):
        return self.filter(returned_at=None)

    def in_use(self):
        return self.open().filter(for_good=False)

    def given(self):
        return self.open().filter(for_good=True)

    def late(self):
        """Overdue, or out for so long that somebody should ask."""
        return self.in_use().filter(Q(due__lt=timezone.localdate()) | Q(due=None, lent_at__lt=timezone.now() - LONG))

    def with_people(self):
        return self.select_related("item__product__category", "item__owner", "source", "holder", "lent_by")


class Loan(models.Model):
    """Something that a person took or got. While it is out it isn't counted as stock.

    An entry is open until the thing is back, goes on to somebody else, or a manager closes it.
    """

    class End(models.TextChoices):
        RETURNED = "returned", "Put back"
        PASSED = "passed", "Passed on"
        CLOSED = "closed", "Closed"

    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="loans")
    quantity = models.PositiveIntegerField()
    # The name is always filled in, `holder` as well when that person has an account.
    person = models.CharField("Who has it", max_length=120)
    holder = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT,
                               related_name="holding")
    for_good = models.BooleanField(default=False)  # given out: nobody expects it back
    source = models.ForeignKey(Location, on_delete=models.PROTECT, related_name="+")
    due = models.DateField("Due back", null=True, blank=True)
    note = models.CharField("What for", max_length=200, blank=True)
    lent_at = models.DateTimeField(auto_now_add=True)
    lent_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT,
                                related_name="+")
    returned_at = models.DateTimeField(null=True, blank=True)  # or passed on, or closed
    ended = models.CharField(max_length=10, choices=End.choices, blank=True)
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
    def held_by(self):
        return self.holder.display_name if self.holder_id else self.person

    @property
    def is_long(self):
        return self.returned_at is None and not self.for_good and self.due is None and self.lent_at < timezone.now() - LONG

    def shown_to(self, actor):
        """Whether this person may know who has it: with the permission, or because it is about them."""
        mine = {self.holder_id, self.lent_by_id, self.item.owner_id} - {None}
        return actor.can("holders.view") or bool(actor.user and actor.user.pk in mine)

    @property
    def is_overdue(self):
        return self.returned_at is None and self.due is not None and self.due < timezone.localdate()


class SavedFilter(models.Model):
    """A combination of catalogue filters that someone uses often. Only they see it."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="saved_filters")
    name = models.CharField(max_length=60)
    query = models.CharField(max_length=600)  # the part of the address after “?”, checked and tidied

    class Meta:
        ordering = [Lower("name")]
        constraints = [models.UniqueConstraint("user", Lower("name"), name="savedfilter_name_unique",
                                               violation_error_message="You already have a filter with this name.")]

    def __str__(self):
        return self.name
