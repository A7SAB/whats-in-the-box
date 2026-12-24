from django.urls import path

from . import scan, views

urlpatterns = [
    # Short, because it goes into printed QR codes: fewer characters make bigger squares.
    path("b/<int:number>", scan.place, name="place"),
    path("b/<int:number>/<str:action>", scan.place, name="place_action"),
    path("b/<int:number>/do/put", scan.place_put, name="place_put"),
    path("b/<int:number>/do/take", scan.place_take, name="place_take"),
    path("b/<int:number>/do/check", scan.place_check, name="place_check"),
    path("manage/locations/labels/", scan.labels, name="labels"),
    path("manage/locations/add-boxes/", scan.add_numbered, name="add_numbered"),
    path("items/", views.catalogue, name="catalogue"),
    path("items/new/", views.item_new, name="item_new"),
    path("items/export/", views.export, name="export"),
    path("items/import/", views.import_page, name="import"),
    path("items/import/template/", views.import_template, name="import_template"),
    path("items/<int:pk>/", views.item_detail, name="item"),
    path("items/<int:pk>/edit/", views.item_edit, name="item_edit"),
    path("items/<int:pk>/stock/", views.item_adjust, name="item_adjust"),
    path("items/<int:pk>/move/", views.item_move, name="item_move"),
    path("items/<int:pk>/archive/", views.item_archive, name="item_archive"),
    path("items/<int:pk>/delete/", views.item_delete, name="item_delete"),
    path("items/<int:pk>/files/", views.attachment_add, name="attachment_add"),
    path("files/<int:pk>/", views.attachment_file, name="attachment"),
    path("files/<int:pk>/delete/", views.attachment_delete, name="attachment_delete"),
    path("manage/categories/", views.categories, name="categories"),
    path("manage/categories/new/", views.category_form, name="category_new"),
    path("manage/categories/<int:pk>/", views.category_form, name="category_edit"),
    path("manage/groups/new/", views.group_form, name="group_new"),
    path("manage/groups/<int:pk>/", views.group_form, name="group_edit"),
    path("manage/locations/", views.locations, name="locations"),
    path("manage/locations/new/", views.location_form, name="location_new"),
    path("manage/locations/<int:pk>/", views.location_form, name="location_edit"),
    path("manage/<str:kind>/<int:pk>/action/", views.entry_action, name="entry_action"),
]
