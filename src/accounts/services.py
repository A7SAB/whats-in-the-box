"""Rules for users, roles and permissions, shared by the browser and the CLI."""
from django.contrib.auth.password_validation import validate_password
from django.contrib.sessions.models import Session
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils.text import slugify

from audit.log import diff, record, snapshot

from . import twofactor
from .capabilities import ADMINISTRATOR, ALL
from .models import Capability, Role, User

PROFILE_FIELDS = ["username", "full_name", "email", "role"]


def _codes(capabilities):
    codes = frozenset(getattr(c, "code", c) for c in capabilities)
    unknown = codes - ALL
    if unknown:
        raise ValidationError(f"Unknown permission: {', '.join(sorted(unknown))}")
    return codes


def _within_reach(actor, codes, what):
    """Nobody can hand out, or take control of, more access than they hold."""
    if actor.unrestricted:
        return
    if not codes <= actor.user.capabilities:
        raise PermissionDenied(f"{what} has permissions that you don't have yourself.")


def _lock_administrators():
    # Serialises changes that could remove the last administrator.
    list(Role.objects.select_for_update().filter(slug=ADMINISTRATOR))


def _ensure_administrator_remains(previous_role):
    if previous_role.is_administrator and not User.objects.filter(role__slug=ADMINISTRATOR, is_active=True).exists():
        raise ValidationError("This is the last active administrator. Make someone else an administrator first.")


def _get(user):
    return User.objects.select_for_update(of=("self",)).select_related("role").get(pk=user.pk)


@transaction.atomic
def create_user(actor, *, username, role, password, full_name="", email="", extra=(), must_change_password=True):
    actor.require("users.manage")
    extra = _codes(extra)
    if extra:
        actor.require("roles.manage")
    _within_reach(actor, role.codes | extra, f"The {role} role" if not extra else "This account")
    user = User(username=username.strip(), role=role, full_name=full_name.strip(), email=email.strip().lower(),
                must_change_password=must_change_password)
    try:
        validate_password(password, user)
    except ValidationError as exc:
        raise ValidationError({"password": exc.messages}) from exc
    user.set_password(password)
    user.full_clean()
    user.save()
    user.extra_capabilities.set(extra)
    record(actor, "user.created", user, {
        "username": [None, user.username], "role": [None, role.name],
        **({"extra permissions": [None, sorted(extra)]} if extra else {})})
    return user


@transaction.atomic
def update_user(actor, user, *, extra=None, **values):
    actor.require("users.manage")
    _lock_administrators()
    user = _get(user)
    _within_reach(actor, user.capabilities, "This account")
    before_role = user.role
    before, old_extra = snapshot(user, PROFILE_FIELDS), frozenset(user.extra_capabilities.values_list("code", flat=True))
    for name, value in values.items():
        if name not in PROFILE_FIELDS:
            raise ValueError(name)
        setattr(user, name, value.strip() if isinstance(value, str) else value)
    user.email = user.email.lower()
    new_extra = old_extra if extra is None else _codes(extra)
    if new_extra != old_extra:
        actor.require("roles.manage")
    access_changed = before["role"] != user.role.name or new_extra != old_extra
    if access_changed:
        if actor.user and actor.user.pk == user.pk:
            raise ValidationError("You can't change your own role or permissions. Ask another administrator.")
        _within_reach(actor, user.role.codes | new_extra, "The new access")
    user.full_clean(exclude=["password"])
    user.save()
    if new_extra != old_extra:
        user.extra_capabilities.set(new_extra)
    if before["role"] != user.role.name:
        _ensure_administrator_remains(before_role)
    changes = diff(before, snapshot(user, PROFILE_FIELDS))
    access = {"role": changes.pop("role")} if "role" in changes else {}
    if new_extra != old_extra:
        access["extra permissions"] = [sorted(old_extra), sorted(new_extra)]
    if changes:
        record(actor, "user.updated", user, changes)
    if access:
        record(actor, "user.permissions", user, access)
    return user


@transaction.atomic
def set_active(actor, user, active):
    actor.require("users.manage")
    _lock_administrators()
    user = _get(user)
    _within_reach(actor, user.capabilities, "This account")
    if actor.user and actor.user.pk == user.pk:
        raise ValidationError("You can't deactivate your own account.")
    if user.is_active == active:
        return user
    user.is_active = active
    user.save(update_fields=["is_active"])
    if not active:
        _ensure_administrator_remains(user.role)
        end_sessions(user)
    record(actor, "user.activated" if active else "user.deactivated", user)
    return user


@transaction.atomic
def reset_password(actor, user, password, must_change=True):
    actor.require("users.manage")
    user = _get(user)
    _within_reach(actor, user.capabilities, "This account")
    try:
        validate_password(password, user)
    except ValidationError as exc:
        raise ValidationError({"password": exc.messages}) from exc
    user.set_password(password)
    user.must_change_password = must_change
    user.save(update_fields=["password", "must_change_password"])
    end_sessions(user)
    record(actor, "user.password_reset", user)
    return user


@transaction.atomic
def change_own_password(actor, password):
    user = _get(actor.user)
    user.set_password(password)
    user.must_change_password = False
    user.save(update_fields=["password", "must_change_password"])
    user.devices.all().delete()
    record(actor, "password.changed", user)
    return user


@transaction.atomic
def reset_two_factor(actor, user):
    actor.require("users.manage")
    user = _get(user)
    _within_reach(actor, user.capabilities, "This account")
    twofactor.disable(actor, user, action="2fa.reset")
    return user


def end_sessions(user):
    """Changing the password already invalidates sessions; this also removes the rows."""
    for session in Session.objects.iterator():
        if session.get_decoded().get("_auth_user_id") == str(user.pk):
            session.delete()
    user.devices.all().delete()


@transaction.atomic
def remove_device(actor, device):
    """People remove their own devices; user managers can remove anyone's, such as a lost phone."""
    if actor.user is None or actor.user.pk != device.user_id:
        actor.require("users.manage")
        _within_reach(actor, device.user.capabilities, "This account")
    record(actor, "device.removed", device.user, note=device.label)
    user = device.user
    device.delete()
    # The session that the device started must end as well.
    for session in Session.objects.iterator():
        data = session.get_decoded()
        if data.get("_auth_user_id") == str(user.pk) and data.get("remembered"):
            session.delete()


@transaction.atomic
def save_role(actor, *, role=None, name, description="", capabilities=()):
    actor.require("roles.manage")
    codes = _codes(capabilities)
    _within_reach(actor, codes, "This role")
    if role is None:
        base = slugify(name)[:60] or "role"
        slug, n = base, 2
        while Role.objects.filter(slug=slug).exists():
            slug, n = f"{base}-{n}", n + 1
        role, before = Role(slug=slug), {}
    else:
        role = Role.objects.select_for_update().get(pk=role.pk)
        if role.is_administrator:
            raise ValidationError("The Administrator role always has every permission and can't be changed.")
        if actor.user and actor.user.role_id == role.pk:
            raise ValidationError("You can't change your own role. Ask another administrator.")
        _within_reach(actor, role.codes, "This role")
        before = {**snapshot(role, ["name", "description"]), "permissions": sorted(role.codes)}
    created = role.pk is None
    role.name, role.description = name.strip(), description.strip()
    role.full_clean()
    role.save()
    role.capabilities.set(Capability.objects.filter(code__in=codes))
    after = {**snapshot(role, ["name", "description"]), "permissions": sorted(codes)}
    changes = diff(before, after)
    if created or changes:
        record(actor, "role.created" if created else "role.updated", role, changes)
    return role


@transaction.atomic
def delete_role(actor, role):
    actor.require("roles.manage")
    role = Role.objects.select_for_update().get(pk=role.pk)
    if role.is_builtin:
        raise ValidationError("Built-in roles can't be deleted.")
    _within_reach(actor, role.codes, "This role")
    if role.users.exists():
        raise ValidationError("People still have this role. Give them another role first.")
    record(actor, "role.deleted", role, {"permissions": [sorted(role.codes), None]})
    role.delete()
