from django import forms
from django.contrib.auth.password_validation import validate_password

from .capabilities import CAPABILITIES
from .models import Role

LENGTH_HINT = "At least 12 characters. A few unrelated words work well."


class LoginForm(forms.Form):
    username = forms.CharField(label="Username or email", max_length=254, widget=forms.TextInput(attrs={
        "autocomplete": "username", "autofocus": True, "autocapitalize": "none", "spellcheck": "false"}))
    password = forms.CharField(max_length=1024, strip=False,
                               widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}))
    remember = forms.BooleanField(label="Keep me signed in on this phone or computer", required=False)


class ConfirmForm(forms.Form):
    password = forms.CharField(label="Your password", max_length=1024, strip=False, widget=forms.PasswordInput(
        attrs={"autocomplete": "current-password", "autofocus": True}))
    code = forms.CharField(label="Code from your authenticator app", max_length=20, widget=forms.TextInput(
        attrs={"autocomplete": "one-time-code", "autocapitalize": "characters", "spellcheck": "false"}))

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        if not user.totp_enabled:
            del self.fields["code"]


class CodeForm(forms.Form):
    code = forms.CharField(label="Code", max_length=20, widget=forms.TextInput(attrs={
        "autocomplete": "one-time-code", "autofocus": True, "autocapitalize": "characters", "spellcheck": "false"}))


def _new_password(label="New password"):
    return forms.CharField(label=label, max_length=1024, strip=False, help_text=LENGTH_HINT,
                           widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}))


class PasswordChangeForm(forms.Form):
    current = forms.CharField(label="Current password", max_length=1024, strip=False,
                              widget=forms.PasswordInput(attrs={"autocomplete": "current-password", "autofocus": True}))
    password = _new_password()
    repeat = forms.CharField(label="New password again", max_length=1024, strip=False,
                             widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}))

    def __init__(self, user, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_current(self):
        if not self.user.check_password(self.cleaned_data["current"]):
            raise forms.ValidationError("That isn't your current password.")
        return self.cleaned_data["current"]

    def clean_password(self):
        validate_password(self.cleaned_data["password"], self.user)
        if self.cleaned_data["password"] == self.cleaned_data.get("current"):
            raise forms.ValidationError("Choose a password that is different from the current one.")
        return self.cleaned_data["password"]

    def clean(self):
        data = super().clean()
        if data.get("password") and data.get("repeat") and data["password"] != data["repeat"]:
            self.add_error("repeat", "The two new passwords don't match.")
        return data


class ExtraCapabilitiesField(forms.MultipleChoiceField):
    widget = forms.CheckboxSelectMultiple

    def __init__(self, **kwargs):
        super().__init__(choices=[(code, label) for code, _, label in CAPABILITIES], required=False, **kwargs)


class UserForm(forms.Form):
    username = forms.CharField(max_length=60, widget=forms.TextInput(attrs={
        "autocomplete": "off", "autocapitalize": "none", "spellcheck": "false"}))
    full_name = forms.CharField(label="Full name", max_length=120, required=False)
    email = forms.EmailField(required=False)
    role = forms.ModelChoiceField(Role.objects.all(), empty_label=None)
    extra = ExtraCapabilitiesField(label="Extra permissions")

    def __init__(self, *args, actor, **kwargs):
        super().__init__(*args, **kwargs)
        if not actor.can("roles.manage"):
            del self.fields["extra"]


class NewUserForm(UserForm):
    password = _new_password("Temporary password")
    field_order = ["username", "full_name", "email", "password", "role", "extra"]


class SetPasswordForm(forms.Form):
    password = _new_password("Temporary password")


class RoleForm(forms.Form):
    name = forms.CharField(max_length=60)
    description = forms.CharField(max_length=200, required=False)
    capabilities = ExtraCapabilitiesField(label="Permissions")


class PasswordOnlyForm(forms.Form):
    password = forms.CharField(label="Your password", max_length=1024, strip=False,
                               widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}))
