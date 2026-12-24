from django.urls import path

from . import views

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("login/code/", views.login_code, name="login_code"),
    path("login/confirm/", views.confirm, name="confirm"),
    path("logout/", views.logout_view, name="logout"),
    path("account/password/", views.password_change, name="password_change"),
    path("account/two-step/", views.two_factor, name="two_factor"),
    path("account/devices/", views.my_devices, name="my_devices"),
    path("account/devices/<int:pk>/remove/", views.device_remove, name="device_remove"),
    path("manage/users/", views.users, name="users"),
    path("manage/users/new/", views.user_new, name="user_new"),
    path("manage/users/<int:pk>/", views.user_edit, name="user_edit"),
    path("manage/users/<int:pk>/active/", views.user_active, name="user_active"),
    path("manage/users/<int:pk>/password/", views.user_password, name="user_password"),
    path("manage/users/<int:pk>/two-step/", views.user_reset_2fa, name="user_reset_2fa"),
    path("manage/roles/", views.roles, name="roles"),
    path("manage/roles/new/", views.role_form, name="role_new"),
    path("manage/roles/<int:pk>/", views.role_form, name="role_edit"),
    path("manage/roles/<int:pk>/delete/", views.role_delete, name="role_delete"),
]
