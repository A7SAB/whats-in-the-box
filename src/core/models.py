import uuid

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from . import appearance


def logo_path(instance, filename):
    return f"attachments/{uuid.uuid4().hex}"


class SiteSettings(models.Model):
    """The one row of settings that administrators can change in the browser."""

    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    site_name = models.CharField("Name shown at the top left", max_length=60, default="What's in the Box",
                                 help_text="For example the name of your branch. It is also in the "
                                           "authenticator app.")
    logo = models.FileField(upload_to=logo_path, blank=True, editable=False)

    address = models.CharField(
        "Address of this site", max_length=253, blank=True,
        help_text="A name or IP address, without https://. It is printed in QR labels.")
    other_addresses = models.CharField(
        "Other addresses that also work", max_length=1000, blank=True,
        help_text="Separate them with commas. When you change the address, the old one is added here, so that "
                  "printed labels keep working.")

    default_theme = models.CharField("Colour theme", max_length=20, choices=appearance.THEME_CHOICES, default="racking")
    default_mode = models.CharField("Light or dark", max_length=10, choices=appearance.MODES, default="auto")
    default_font = models.CharField("Font", max_length=20, choices=appearance.FONT_CHOICES, default="barlow")
    default_text_size = models.CharField("Text size", max_length=10, choices=appearance.TEXT_SIZES, default="normal")
    default_density = models.CharField("Row spacing", max_length=12, choices=appearance.DENSITIES, default="comfortable")
    allow_personal_appearance = models.BooleanField("Let people choose their own theme and font", default=True)

    public_labels = models.BooleanField(
        "Scanning a label shows what is there without signing in", default=True,
        help_text="A shelf or box shows names and quantities. An item shows what it is and where it belongs, never who has it. "
                  "Putting in, taking out and everything else needs an account.")
    low_stock_enabled = models.BooleanField("Show low-stock warnings", default=True)
    page_size = models.PositiveSmallIntegerField("Items per page", default=25,
                                                 validators=[MinValueValidator(10), MaxValueValidator(200)])

    unsorted_group = models.ForeignKey("inventory.Group", null=True, blank=True, editable=False,
                                       on_delete=models.SET_NULL, related_name="+")

    remember_days = models.PositiveSmallIntegerField(
        "Let people stay signed in on their own phone for this many days (0 turns it off)", default=30,
        validators=[MaxValueValidator(90)])
    email_domains = models.CharField(
        "Reports can only be emailed to these domains", max_length=300, blank=True,
        help_text="Separate them with commas, for example company.com. Leave empty to allow any address.")
    session_idle_minutes = models.PositiveSmallIntegerField(
        "Sign people out after this many idle minutes", default=30,
        validators=[MinValueValidator(5), MaxValueValidator(480)])
    require_admin_2fa = models.BooleanField(
        "Require two-step sign-in for accounts with administrative access", default=False)

    backup_enabled = models.BooleanField("Back up automatically every day", default=True)
    backup_hour = models.PositiveSmallIntegerField("Hour to run (0 to 23)", default=2,
                                                   validators=[MaxValueValidator(23)])
    backup_retention_days = models.PositiveSmallIntegerField(
        "Delete backups older than this many days", default=30,
        validators=[MinValueValidator(1), MaxValueValidator(3650)])
    backup_keep_minimum = models.PositiveSmallIntegerField(
        "Always keep at least this many backups", default=7,
        validators=[MinValueValidator(1), MaxValueValidator(365)])

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(id=1), name="only_one_settings_row")]

    def __str__(self):
        return "Settings"

    @classmethod
    def load(cls):
        return cls.objects.get_or_create(pk=1)[0]


class BackupJob(models.Model):
    """One backup run. The files on disk remain the source of truth."""

    class Status(models.TextChoices):
        REQUESTED = "requested", "Waiting to start"
        RUNNING = "running", "Running"
        DONE = "done", "Finished"
        FAILED = "failed", "Failed"

    class Trigger(models.TextChoices):
        SCHEDULE = "schedule", "Daily schedule"
        MANUAL = "manual", "Requested in the browser"
        CLI = "cli", "Command line"
        RESTORE = "restore", "Before a restore"

    status = models.CharField(max_length=12, choices=Status.choices, default=Status.REQUESTED, db_index=True)
    trigger = models.CharField(max_length=12, choices=Trigger.choices)
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT,
                                     related_name="+")
    requested_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    filename = models.CharField(max_length=120, blank=True)
    size = models.BigIntegerField(null=True, blank=True)
    error = models.TextField(blank=True)

    class Meta:
        ordering = ["-requested_at", "-id"]

    def __str__(self):
        return f"{self.get_trigger_display()} {self.requested_at:%Y-%m-%d %H:%M}"


class RestoreJob(models.Model):
    """A backup that someone uploaded, checked and perhaps confirmed.

    The scheduler carries it out, because only it can save a safety backup first.
    """

    class Status(models.TextChoices):
        CHECKED = "checked", "Waiting for your confirmation"
        REQUESTED = "requested", "Starting"
        RUNNING = "running", "Running"
        DONE = "done", "Restored"
        FAILED = "failed", "Failed"

    kind = models.CharField(max_length=10, choices=[
        ("inventory", "Inventory"), ("config", "Configuration"), ("full", "Full backup")])
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.CHECKED)
    summary = models.CharField(max_length=300)
    made_at = models.DateTimeField()  # when the backup was made
    upload = models.CharField(max_length=100, blank=True)  # file name in the incoming folder
    # A configuration, encrypted with this server's key, or notes on a full backup. Emptied afterwards.
    payload = models.TextField(blank=True)
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    safety = models.CharField(max_length=120, blank=True)
    error = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.get_kind_display().removesuffix(' backup')} backup of {self.made_at:%Y-%m-%d %H:%M}"
