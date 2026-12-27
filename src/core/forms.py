from django import forms
from django.conf import settings

from accounts.models import User

from .address import clean_host, split_hosts
from .models import SiteSettings


class SettingsForm(forms.ModelForm):
    class Meta:
        model = SiteSettings
        fields = ["site_name", "address", "other_addresses",
                  "default_theme", "default_mode", "default_font", "default_text_size", "default_density",
                  "allow_personal_appearance", "low_stock_enabled", "page_size", "public_labels", "email_domains",
                  "remember_days", "session_idle_minutes", "require_admin_2fa", "backup_enabled", "backup_hour",
                  "backup_retention_days", "backup_keep_minimum"]
        widgets = {"address": forms.TextInput(attrs={"inputmode": "url", "autocapitalize": "none", "spellcheck": "false"})}

    def clean_address(self):
        return clean_host(self.cleaned_data["address"])

    def clean_other_addresses(self):
        return ", ".join(dict.fromkeys(clean_host(part) for part in split_hosts(self.cleaned_data["other_addresses"])))


class AppearanceForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["theme", "mode", "font", "text_size", "density"]


class PassphraseForm(forms.Form):
    passphrase = forms.CharField(max_length=200, min_length=12, strip=False, help_text=(
        "At least 12 characters. Without it the file can't be opened, not even by you, so write it down."),
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}))
    repeat = forms.CharField(label="Passphrase again", max_length=200, strip=False,
                             widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}))

    def clean(self):
        data = super().clean()
        if data.get("passphrase") and data["passphrase"] != data.get("repeat"):
            self.add_error("repeat", "The two passphrases don't match.")
        return data


class RestoreForm(forms.Form):
    file = forms.FileField(label="Backup file",
                           widget=forms.FileInput(attrs={"accept": ".tar,.zip,.config",
                                                       "data-max-mb": settings.MAX_RESTORE_MB}))
    passphrase = forms.CharField(label="Passphrase", max_length=200, strip=False, required=False, help_text=(
        "Only for a configuration backup."), widget=forms.PasswordInput(attrs={"autocomplete": "off"}))


class LogoForm(forms.Form):
    logo = forms.FileField(label="Your own logo", required=False,
                           widget=forms.FileInput(attrs={"accept": "image/jpeg,image/png,image/webp"}))
    remove_logo = forms.BooleanField(label="Go back to the standard logo", required=False)
