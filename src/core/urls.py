from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("healthz", views.healthz, name="healthz"),
    path("appearance/", views.appearance, name="appearance"),
    path("appearance/mode/", views.switch_mode, name="switch_mode"),
    path("manage/", views.administration, name="administration"),
    path("manage/settings/", views.settings_page, name="settings"),
    path("manage/backups/", views.backups_page, name="backups"),
    path("manage/backups/<str:name>/download/", views.backup_download, name="backup_download"),
]
