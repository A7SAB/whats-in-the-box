import time

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_not_required
from django.core.exceptions import ValidationError
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_POST, require_safe

from audit.log import record
from core.actor import Actor, PasswordNeeded
from core.models import SiteSettings
from core.web import apply_errors, attempt, needs

from . import devices, services, throttle, twofactor
from .backends import find_user
from .capabilities import CAPABILITIES
from .forms import (
    CodeForm,
    ConfirmForm,
    LoginForm,
    NewUserForm,
    PasswordChangeForm,
    PasswordOnlyForm,
    RoleForm,
    SetPasswordForm,
    UserForm,
)
from .models import Device, Role, User

CODE_STEP_SECONDS = 300


def _next(request, value):
    safe = url_has_allowed_host_and_scheme(value, {request.get_host()}, require_https=request.is_secure())
    return value if value and safe else "dashboard"


def _finish_login(request, user, target, remember=False):
    login(request, user)  # issues a new session key
    request.session["started"] = request.session["seen"] = int(time.time())
    request.session.pop("remembered", None)
    record(Actor.web(user, request.client_ip), "login.success", user)
    response = redirect(_next(request, target))
    remembered = devices.remember(request, user) if remember else None
    if remembered:
        devices.set_cookie(response, *remembered)
    return response


def _visitor(request, user):
    """The identity to log for someone who hasn't proved who they are.

    A name that matches no account is not stored: people sometimes type their
    password into the username box.
    """
    return Actor(name=user.username if user else "(unknown account)", source="web", ip=request.client_ip)


def _wait_message(seconds):
    minutes = max(1, -(-seconds // 60))
    return f"Too many attempts. Try again in {minutes} minute{'s' if minutes > 1 else ''}."


@login_not_required
@never_cache
@sensitive_post_parameters("password")
def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = LoginForm(request.POST or None)
    status = 200
    if request.method == "POST" and form.is_valid():
        name = form.cleaned_data["username"].strip()
        account = find_user(name)
        limits = throttle.login_limits(account.pk if account else name.lower(), request.client_ip)
        wait, just_locked = throttle.attempt(limits)
        if wait:
            if just_locked:
                record(_visitor(request, account), "login.blocked", account)
            form.add_error(None, _wait_message(wait))
            status = 429
        else:
            user = authenticate(request, username=name, password=form.cleaned_data["password"])
            if user is None:
                record(_visitor(request, account), "login.failed", account)
                form.add_error(None, "The username or password is wrong.")
            else:
                throttle.clear_after_success(limits)
                target = request.POST.get("next", "")
                if user.totp_enabled:
                    request.session.cycle_key()
                    request.session["code_step"] = {"user": user.pk, "at": int(time.time()), "next": target,
                                                    "remember": form.cleaned_data["remember"],
                                                    "check": user.get_session_auth_hash()}
                    return redirect("login_code")
                return _finish_login(request, user, target, form.cleaned_data["remember"])
    return render(request, "auth/login.html", {
        "form": form, "next": request.POST.get("next") or request.GET.get("next", ""),
        "expired": getattr(request, "session_expired", False), "no_accounts": not User.objects.exists()}, status=status)


@login_not_required
@never_cache
def login_code(request):
    step = request.session.get("code_step")
    user = User.objects.filter(pk=step["user"], is_active=True).first() if step else None
    if (user is None or time.time() - step["at"] > CODE_STEP_SECONDS
            or step["check"] != user.get_session_auth_hash()):
        request.session.pop("code_step", None)
        return redirect("login")
    form = CodeForm(request.POST or None)
    status = 200
    if request.method == "POST" and form.is_valid():
        limits = throttle.code_limits(user.pk)
        wait, just_locked = throttle.attempt(limits)
        if wait:
            if just_locked:
                record(_visitor(request, user), "login.blocked", user, note="Two-step code")
            form.add_error(None, _wait_message(wait))
            status = 429
        elif twofactor.verify(Actor.web(user, request.client_ip), user, form.cleaned_data["code"]):
            throttle.clear_after_success(limits)
            del request.session["code_step"]
            return _finish_login(request, user, step["next"], step["remember"])
        else:
            record(_visitor(request, user), "login.failed", user, note="Wrong two-step code")
            form.add_error("code", "That code isn't right, or it was already used. Wait for the next one.")
    return render(request, "auth/code.html", {"form": form}, status=status)


@login_not_required
@require_POST
def logout_view(request):
    if request.user.is_authenticated:
        record(request.actor, "logout", request.user)
    devices.forget(request)
    logout(request)
    response = redirect("login")
    response.delete_cookie(devices.COOKIE, samesite="Lax")
    return response


@never_cache
@sensitive_post_parameters()
def confirm(request):
    """Turn a remembered device's limited session into a full one."""
    target = request.POST.get("next") or request.GET.get("next", "")
    if not request.actor.remembered:
        return redirect(_next(request, target))
    user = request.user
    form = ConfirmForm(request.POST or None, user=user)
    status = 200
    if request.method == "POST" and form.is_valid():
        limits = throttle.code_limits(f"password-{user.pk}")
        wait, just_locked = throttle.attempt(limits)
        if wait:
            if just_locked:
                record(request.actor, "login.blocked", user, note="Confirming the password")
            form.add_error(None, _wait_message(wait))
            status = 429
        elif user.check_password(form.cleaned_data["password"]) and (
                not user.totp_enabled or twofactor.verify(request.actor, user, form.cleaned_data["code"])):
            throttle.clear_after_success(limits)
            request.session.cycle_key()
            request.session["started"] = request.session["seen"] = int(time.time())
            del request.session["remembered"]
            record(request.actor, "login.confirmed", user)
            return redirect(_next(request, target))
        else:
            record(request.actor, "login.failed", user, note="Confirming the password")
            form.add_error(None, "That isn't right. Check your password" +
                           (" and code." if user.totp_enabled else "."))
    return render(request, "auth/confirm.html", {"form": form, "next": target}, status=status)


@require_safe
def my_devices(request):
    return render(request, "account/devices.html", {"devices": request.user.devices.all()})


@require_POST
def device_remove(request, pk):
    device = get_object_or_404(Device.objects.select_related("user__role"), pk=pk)
    mine = device.user_id == request.user.pk
    if not mine and not request.actor.can("users.manage"):
        raise Http404
    attempt(request, services.remove_device, request.actor, device, success=f"Signed out {device}.")
    return redirect("my_devices") if mine else redirect("user_edit", device.user_id)


# --- Your own account -------------------------------------------------------

@sensitive_post_parameters()
def password_change(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if request.method == "POST":
        # A stolen open session must not allow unlimited guessing of the password.
        limits = throttle.code_limits(f"password-{request.user.pk}")
        wait, _ = throttle.attempt(limits)
        if wait:
            form = PasswordChangeForm(request.user)
            messages.error(request, _wait_message(wait))
        elif form.is_valid():
            throttle.clear_after_success(limits)
            user = services.change_own_password(request.actor, form.cleaned_data["password"])
            update_session_auth_hash(request, user)  # stay signed in here; other sessions end
            messages.success(request, "Password changed. Other devices have been signed out.")
            return redirect("dashboard")
        elif "current" not in form.errors:
            throttle.clear_after_success(limits)
    return render(request, "account/password.html", {"form": form, "forced": request.user.must_change_password})


@never_cache
def two_factor(request):
    if request.actor.remembered:
        raise PasswordNeeded
    user, site = request.user, SiteSettings.load()
    required = site.require_admin_2fa and user.has_administrative_access
    if user.totp_enabled:
        form = PasswordOnlyForm(request.POST or None)
        if request.method == "POST" and form.is_valid():
            limits = throttle.code_limits(f"password-{user.pk}")
            wait, _ = throttle.attempt(limits)
            if wait:
                form.add_error("password", _wait_message(wait))
            elif required:
                form.add_error(None, "Your account must use two-step sign-in.")
            elif user.check_password(form.cleaned_data["password"]):
                throttle.clear_after_success(limits)
                twofactor.disable(request.actor, user)
                messages.success(request, "Two-step sign-in is off.")
                return redirect("two_factor")
            else:
                form.add_error("password", "That isn't your password.")
        return render(request, "account/two_factor_on.html", {
            "form": form, "required": required, "left": user.recovery_codes.filter(used_at=None).count()})

    form = CodeForm(request.POST or None)
    secret = request.session.get("new_totp") or twofactor.new_secret()
    request.session["new_totp"] = secret
    if request.method == "POST" and form.is_valid():
        codes = twofactor.enable(request.actor, user, secret, form.cleaned_data["code"])
        if codes:
            del request.session["new_totp"]
            return render(request, "account/recovery_codes.html", {"codes": codes})
        form.add_error("code", "That code doesn't match. Check that the clock on your phone is right.")
    return render(request, "account/two_factor_setup.html", {
        "form": form, "secret": " ".join(secret[i:i + 4] for i in range(0, len(secret), 4)),
        "qr": twofactor.qr_svg(user, secret, site.site_name), "required": required})


# --- Users ------------------------------------------------------------------

@needs("users.manage")
@require_safe
def users(request):
    return render(request, "manage/users.html", {
        "section": "users", "people": User.objects.select_related("role").order_by("-is_active", "username")})


def _role_help():
    labels = {code: label for code, _, label in CAPABILITIES}
    return [{"role": role, "labels": [labels[c] for c, _, _ in CAPABILITIES if c in role.codes]}
            for role in Role.objects.all()]


@needs("users.manage")
@sensitive_post_parameters("password")
def user_new(request):
    standard = Role.objects.filter(slug="standard-user").first()
    form = NewUserForm(request.POST or None, actor=request.actor, initial={"role": standard})
    if request.method == "POST" and form.is_valid():
        try:
            user = services.create_user(request.actor, **form.cleaned_data)
        except ValidationError as exc:
            apply_errors(form, exc)
        else:
            messages.success(request, f"Created {user}. They choose their own password when they first sign in.")
            return redirect("users")
    return render(request, "manage/user_form.html", {"form": form, "section": "users", "roles": _role_help()})


@needs("users.manage")
def user_edit(request, pk):
    person = get_object_or_404(User.objects.select_related("role"), pk=pk)
    form = UserForm(request.POST or None, actor=request.actor, initial={
        "username": person.username, "full_name": person.full_name, "email": person.email, "role": person.role_id,
        "extra": list(person.extra_capabilities.values_list("code", flat=True))})
    if request.method == "POST" and form.is_valid():
        try:
            services.update_user(request.actor, person, **form.cleaned_data)
        except ValidationError as exc:
            apply_errors(form, exc)
        else:
            messages.success(request, "User saved.")
            return redirect("users")
    return render(request, "manage/user_form.html", {
        "form": form, "person": person, "section": "users", "roles": _role_help(), "password_form": SetPasswordForm(),
        "holding": person.holding.in_use().with_people(), "owned_count": person.owned_items.active().count(),
        "devices": person.devices.all()})


@needs("users.manage")
@require_POST
def user_active(request, pk):
    person = get_object_or_404(User, pk=pk)
    active = request.POST.get("active") == "1"
    attempt(request, services.set_active, request.actor, person, active,
            success=f"{person} can sign in again." if active else f"{person} can no longer sign in.")
    return redirect("user_edit", pk)


@needs("users.manage")
@require_POST
@sensitive_post_parameters()
def user_password(request, pk):
    person = get_object_or_404(User, pk=pk)
    form = SetPasswordForm(request.POST)
    if form.is_valid():
        attempt(request, services.reset_password, request.actor, person, form.cleaned_data["password"],
                success=f"Temporary password set. {person} chooses a new one at the next sign-in.")
    else:
        messages.error(request, "Enter a temporary password.")
    return redirect("user_edit", pk)


@needs("users.manage")
@require_POST
def user_reset_2fa(request, pk):
    person = get_object_or_404(User, pk=pk)
    attempt(request, services.reset_two_factor, request.actor, person,
            success=f"Two-step sign-in is off for {person}.")
    return redirect("user_edit", pk)


# --- Roles ------------------------------------------------------------------

@needs("roles.manage")
@require_safe
def roles(request):
    return render(request, "manage/roles.html", {"section": "roles", "roles": _role_help()})


@needs("roles.manage")
def role_form(request, pk=None):
    role = get_object_or_404(Role, pk=pk) if pk else None
    form = RoleForm(request.POST or None, initial={
        "name": role.name, "description": role.description, "capabilities": sorted(role.codes)} if role else {})
    if request.method == "POST" and form.is_valid():
        try:
            services.save_role(request.actor, role=role, **form.cleaned_data)
        except ValidationError as exc:
            apply_errors(form, exc)
        else:
            messages.success(request, "Role saved.")
            return redirect("roles")
    return render(request, "manage/role_form.html", {"form": form, "role": role, "section": "roles"})


@needs("roles.manage")
@require_POST
def role_delete(request, pk):
    role = get_object_or_404(Role, pk=pk)
    done = attempt(request, services.delete_role, request.actor, role, success=f"Deleted the role {role}.")
    return redirect("roles") if done else redirect("role_edit", pk)
