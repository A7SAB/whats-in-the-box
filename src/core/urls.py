from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("address-ok", views.address_ok, name="address_ok"),
    path("healthz", views.healthz, name="healthz"),
    path("appearance/", views.appearance, name="appearance"),
    path("appearance/mode/", views.switch_mode, name="switch_mode"),
    path("manage/", views.administration, name="administration"),
    path("manage/settings/", views.settings_page, name="settings"),
    path("manage/backups/", views.backups_page, name="backups"),
    path("manage/backups/inventory/", views.inventory_backup, name="inventory_backup"),
    path("manage/backups/configuration/", views.config_backup, name="config_backup"),
    path("manage/backups/restore/", views.restore_upload, name="restore_upload"),
    path("manage/backups/restore/<int:pk>/", views.restore_confirm, name="restore_confirm"),
    path("logo/", views.logo, name="logo"),
    path("manage/backups/<str:name>/download/", views.backup_download, name="backup_download"),
]
