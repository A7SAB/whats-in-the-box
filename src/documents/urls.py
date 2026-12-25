from django.urls import path

from . import views

urlpatterns = [
    path("items/pick/", views.pick, name="pick"),
    path("report/", views.report, name="report"),
    path("report/who-has-what/", views.holders_report, name="holders_report"),
    path("attention/shopping/", views.shopping_list, name="shopping_list"),
    path("attention/shopping/csv/", views.shopping_csv, name="shopping_csv"),
    path("report/sent/", views.sent, name="sent"),
    path("labels/", views.labels, name="labels"),
    path("documents/<uuid:pk>/", views.pdf, name="document"),
    path("documents/<uuid:pk>/page/<int:number>/", views.page, name="document_page"),
    path("documents/<uuid:pk>/send/", views.send, name="send"),
]
