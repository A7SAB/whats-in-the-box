from django import forms

from accounts.models import User

from .models import SiteSettings


class SettingsForm(forms.ModelForm):
    class Meta:
        model = SiteSettings
        fields = ["site_name", "default_theme", "default_mode", "default_font", "default_text_size", "default_density",
                  "allow_personal_appearance", "low_stock_enabled", "page_size", "remember_days",
                  "session_idle_minutes", "require_admin_2fa", "backup_enabled", "backup_hour",
                  "backup_retention_days", "backup_keep_minimum"]


class AppearanceForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["theme", "mode", "font", "text_size", "density"]
