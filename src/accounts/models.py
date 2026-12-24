from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.core.validators import RegexValidator
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone
from django.utils.functional import cached_property

from core import appearance

from .capabilities import ADMINISTRATIVE, ADMINISTRATOR


class Capability(models.Model):
    code = models.CharField(max_length=40, primary_key=True)
    area = models.CharField(max_length=40)
    label = models.CharField(max_length=120)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.label


class Role(models.Model):
    name = models.CharField(max_length=60)
    slug = models.SlugField(max_length=70, unique=True)
    description = models.CharField(max_length=200, blank=True)
    is_builtin = models.BooleanField(default=False, editable=False)
    capabilities = models.ManyToManyField(Capability, blank=True, related_name="roles")

    class Meta:
        ordering = ["name"]
        constraints = [models.UniqueConstraint(Lower("name"), name="role_name_unique",
                                               violation_error_message="There is already a role with this name.")]

    def __str__(self):
        return self.name

    @property
    def is_administrator(self):
        return self.slug == ADMINISTRATOR

    @cached_property
    def codes(self):
        return frozenset(self.capabilities.values_list("code", flat=True))


class UserManager(BaseUserManager):
    def get_by_natural_key(self, username):
        return self.get(username__iexact=username)


class User(AbstractBaseUser):
    username = models.CharField(
        max_length=60,
        validators=[RegexValidator(r"^[\w.-]+\Z", "Use letters, numbers, dots, dashes and underscores only.")])
    email = models.EmailField(blank=True)
    full_name = models.CharField("Full name", max_length=120, blank=True)
    role = models.ForeignKey(Role, on_delete=models.PROTECT, related_name="users")
    extra_capabilities = models.ManyToManyField(Capability, blank=True, related_name="+")
    is_active = models.BooleanField(default=True)
    must_change_password = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now, editable=False)

    # Two-step sign-in. The secret is encrypted with FIELD_ENCRYPTION_KEY.
    totp_secret = models.TextField(blank=True, editable=False)
    totp_enabled = models.BooleanField(default=False, editable=False)
    totp_last_step = models.BigIntegerField(default=0, editable=False)

    # Personal appearance. Blank means "use the branch default".
    theme = models.CharField(max_length=20, blank=True, choices=appearance.THEME_CHOICES)
    mode = models.CharField(max_length=10, blank=True, choices=appearance.MODES)
    font = models.CharField(max_length=20, blank=True, choices=appearance.FONT_CHOICES)
    text_size = models.CharField(max_length=10, blank=True, choices=appearance.TEXT_SIZES)
    density = models.CharField(max_length=12, blank=True, choices=appearance.DENSITIES)

    USERNAME_FIELD = "username"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS = []
    objects = UserManager()

    class Meta:
        ordering = ["username"]
        constraints = [
            models.UniqueConstraint(Lower("username"), name="user_username_unique",
                                    violation_error_message="This username is already taken."),
            models.UniqueConstraint(Lower("email"), condition=~models.Q(email=""), name="user_email_unique",
                                    violation_error_message="Another account uses this email address."),
        ]

    def __str__(self):
        return self.username

    @property
    def display_name(self):
        return self.full_name or self.username

    @cached_property
    def capabilities(self):
        extra = self.extra_capabilities.values_list("code", flat=True) if self.pk else ()
        return self.role.codes | frozenset(extra)

    def can(self, code):
        return code in self.capabilities

    @property
    def is_administrator(self):
        return self.role.is_administrator

    @property
    def has_administrative_access(self):
        return bool(self.capabilities & ADMINISTRATIVE)


class RecoveryCode(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="recovery_codes")
    digest = models.CharField(max_length=64)
    used_at = models.DateTimeField(null=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "digest"], name="recovery_code_unique")]

    def __str__(self):
        return f"Recovery code {self.pk}"


class Device(models.Model):
    """A phone or computer that stays signed in.

    The cookie holds "id:token"; only a hash of the token is stored. The token
    changes each time it is used, so a copied cookie is noticed: whichever copy
    is used second no longer matches, and the device is signed out.
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="devices")
    label = models.CharField(max_length=80)
    digest = models.CharField(max_length=64)
    previous_digest = models.CharField(max_length=64, blank=True)
    rotated_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    class Meta:
        ordering = ["-rotated_at"]

    def __str__(self):
        return self.label


class LoginThrottle(models.Model):
    """Attempt counters, kept in the database so all workers share them."""

    key = models.CharField(max_length=64, primary_key=True)
    attempts = models.PositiveIntegerField(default=0)
    window_started = models.DateTimeField()
    locked_until = models.DateTimeField(null=True)

    def __str__(self):
        return self.key[:8]
