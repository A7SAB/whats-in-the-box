from django import forms

from accounts.models import User

from .models import SiteSettings


class SettingsForm(forms.ModelForm):
    class Meta:
        model = SiteSettings
        fields = ["site_name", "default_theme", "default_mode", "default_font", "default_text_size", "default_density",
                  "allow_personal_appearance", "low_stock_enabled", "page_size", "public_labels", "email_domains",
                  "remember_days", "session_idle_minutes", "require_admin_2fa", "backup_enabled", "backup_hour",
                  "backup_retention_days", "backup_keep_minimum"]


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
    file = forms.FileField(label="Inventory or configuration backup",
                           widget=forms.FileInput(attrs={"accept": ".zip,.config"}))
    passphrase = forms.CharField(label="Passphrase", max_length=200, strip=False, required=False, help_text=(
        "Only for a configuration backup."), widget=forms.PasswordInput(attrs={"autocomplete": "off"}))


class LogoForm(forms.Form):
    logo = forms.FileField(label="Your own logo", required=False,
                           widget=forms.FileInput(attrs={"accept": "image/jpeg,image/png,image/webp"}))
    remove_logo = forms.BooleanField(label="Go back to the standard logo", required=False)
