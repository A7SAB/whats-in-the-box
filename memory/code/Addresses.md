---
generated: true
kind: overview
tags: [code/overview]
---

# Addresses

Every page and button of the application. Administrators may use all of them. Who else may comes from the lists in [tests.test_access](tests.test_access.md). A test compares those with the code.

## core

| Address | Name | View | Who |
| --- | --- | --- | --- |
| `/` | `dashboard` | [core.views](core.views.md) `dashboard` | Everybody signed in |
| `/address-ok` | `address_ok` | [core.views](core.views.md) `address_ok` | Without signing in |
| `/healthz` | `healthz` | [core.views](core.views.md) `healthz` | Without signing in |
| `/appearance/` | `appearance` | [core.views](core.views.md) `appearance` | Everybody signed in |
| `/appearance/mode/` | `switch_mode` | [core.views](core.views.md) `switch_mode` | Everybody signed in |
| `/manage/` | `administration` | [core.views](core.views.md) `administration` | Everybody signed in |
| `/manage/settings/` | `settings` | [core.views](core.views.md) `settings_page` | Administrators |
| `/manage/backups/` | `backups` | [core.views](core.views.md) `backups_page` | Administrators |
| `/manage/backups/inventory/` | `inventory_backup` | [core.views](core.views.md) `inventory_backup` | Administrators |
| `/manage/backups/configuration/` | `config_backup` | [core.views](core.views.md) `config_backup` | Administrators |
| `/manage/backups/restore/` | `restore_upload` | [core.views](core.views.md) `restore_upload` | Administrators |
| `/manage/backups/restore/<int:pk>/` | `restore_confirm` | [core.views](core.views.md) `restore_confirm` | Administrators |
| `/logo/` | `logo` | [core.views](core.views.md) `logo` | Without signing in |
| `/manage/backups/<str:name>/download/` | `backup_download` | [core.views](core.views.md) `backup_download` | Administrators |

## accounts

| Address | Name | View | Who |
| --- | --- | --- | --- |
| `/login/` | `login` | [accounts.views](accounts.views.md) `login_view` | Without signing in |
| `/login/code/` | `login_code` | [accounts.views](accounts.views.md) `login_code` | Without signing in |
| `/login/confirm/` | `confirm` | [accounts.views](accounts.views.md) `confirm` | Everybody signed in |
| `/logout/` | `logout` | [accounts.views](accounts.views.md) `logout_view` | Without signing in |
| `/account/password/` | `password_change` | [accounts.views](accounts.views.md) `password_change` | Everybody signed in |
| `/account/two-step/` | `two_factor` | [accounts.views](accounts.views.md) `two_factor` | Everybody signed in |
| `/account/devices/` | `my_devices` | [accounts.views](accounts.views.md) `my_devices` | Everybody signed in |
| `/account/devices/<int:pk>/remove/` | `device_remove` | [accounts.views](accounts.views.md) `device_remove` | Everybody signed in |
| `/manage/users/` | `users` | [accounts.views](accounts.views.md) `users` | Administrators |
| `/manage/users/new/` | `user_new` | [accounts.views](accounts.views.md) `user_new` | Administrators |
| `/manage/users/<int:pk>/` | `user_edit` | [accounts.views](accounts.views.md) `user_edit` | Administrators |
| `/manage/users/<int:pk>/active/` | `user_active` | [accounts.views](accounts.views.md) `user_active` | Administrators |
| `/manage/users/<int:pk>/password/` | `user_password` | [accounts.views](accounts.views.md) `user_password` | Administrators |
| `/manage/users/<int:pk>/two-step/` | `user_reset_2fa` | [accounts.views](accounts.views.md) `user_reset_2fa` | Administrators |
| `/manage/roles/` | `roles` | [accounts.views](accounts.views.md) `roles` | Administrators |
| `/manage/roles/new/` | `role_new` | [accounts.views](accounts.views.md) `role_form` | Administrators |
| `/manage/roles/<int:pk>/` | `role_edit` | [accounts.views](accounts.views.md) `role_form` | Administrators |
| `/manage/roles/<int:pk>/delete/` | `role_delete` | [accounts.views](accounts.views.md) `role_delete` | Administrators |

## audit

| Address | Name | View | Who |
| --- | --- | --- | --- |
| `/manage/audit/` | `audit` | [audit.views](audit.views.md) `audit` | Managers |

## inventory

| Address | Name | View | Who |
| --- | --- | --- | --- |
| `/b/<int:number>` | `place` | [inventory.scan](inventory.scan.md) `place` | Everybody signed in |
| `/b/<int:number>-<slug:code>` | `place_public` | [inventory.scan](inventory.scan.md) `place_public` | Without signing in |
| `/b/<int:number>/<str:action>` | `place_action` | [inventory.scan](inventory.scan.md) `place` | Everybody signed in |
| `/b/<int:number>/do/put` | `place_put` | [inventory.scan](inventory.scan.md) `place_put` | Everybody signed in |
| `/b/<int:number>/do/take` | `place_take` | [inventory.scan](inventory.scan.md) `place_take` | Everybody signed in |
| `/b/<int:number>/do/label` | `place_label` | [inventory.scan](inventory.scan.md) `place_label` | Everybody signed in |
| `/b/<int:number>/do/undo` | `place_undo` | [inventory.scan](inventory.scan.md) `place_undo` | Everybody signed in |
| `/b/<int:number>/do/check` | `place_check` | [inventory.scan](inventory.scan.md) `place_check` | Everybody signed in |
| `/items/` | `catalogue` | [inventory.views](inventory.views.md) `catalogue` | Everybody signed in |
| `/attention/` | `attention` | [inventory.attention](inventory.attention.md) `attention` | Everybody signed in |
| `/items/new/` | `item_new` | [inventory.adding](inventory.adding.md) `item_new` | Standard users and managers |
| `/i/<int:pk>` | `item_short` | [inventory.views](inventory.views.md) `item_short` | Everybody signed in |
| `/i/<int:pk>-<slug:code>` | `item_public` | [inventory.scan](inventory.scan.md) `item_public` | Without signing in |
| `/loans/` | `loans` | [inventory.views](inventory.views.md) `loans` | Everybody signed in |
| `/loans/<int:pk>/return/` | `loan_return` | [inventory.views](inventory.views.md) `loan_return` | Standard users and managers |
| `/loans/<int:pk>/pass/` | `loan_pass` | [inventory.views](inventory.views.md) `loan_pass` | Standard users and managers |
| `/loans/<int:pk>/close/` | `loan_close` | [inventory.views](inventory.views.md) `loan_close` | Managers |
| `/given/` | `given` | [inventory.views](inventory.views.md) `given` | Managers |
| `/mine/` | `my_items` | [inventory.views](inventory.views.md) `my_items` | Everybody signed in |
| `/mine/everybody/` | `personal_things` | [inventory.views](inventory.views.md) `personal_things` | Managers |
| `/items/<int:pk>/take/` | `item_take` | [inventory.views](inventory.views.md) `item_take` | Standard users and managers |
| `/items/<int:pk>/take-over/` | `item_take_over` | [inventory.views](inventory.views.md) `item_take_over` | Standard users and managers |
| `/categories/<int:pk>/picture/` | `category_image` | [inventory.views](inventory.views.md) `category_image` | Everybody signed in |
| `/models/<int:pk>/` | `model` | [inventory.views](inventory.views.md) `model_detail` | Everybody signed in |
| `/models/<int:pk>/edit/` | `model_edit` | [inventory.editing](inventory.editing.md) `model_edit` | Standard users and managers |
| `/models/<int:pk>/serials/` | `model_serials` | [inventory.views](inventory.views.md) `model_serials` | Standard users and managers |
| `/models/<int:pk>/versions/new/` | `version_new` | [inventory.views](inventory.views.md) `version_form` | Standard users and managers |
| `/models/<int:pk>/versions/<int:version>/` | `version_edit` | [inventory.views](inventory.views.md) `version_form` | Standard users and managers |
| `/models/<int:pk>/versions/<int:version>/delete/` | `version_delete` | [inventory.views](inventory.views.md) `version_delete` | Standard users and managers |
| `/models/<int:pk>/combine/` | `model_combine` | [inventory.views](inventory.views.md) `model_combine` | Standard users and managers |
| `/models/<int:pk>/archive/` | `model_archive` | [inventory.views](inventory.views.md) `model_archive` | Standard users and managers |
| `/models/<int:pk>/delete/` | `model_delete` | [inventory.views](inventory.views.md) `model_delete` | Standard users and managers |
| `/models/<int:pk>/picture/` | `model_image` | [inventory.views](inventory.views.md) `model_image` | Everybody signed in |
| `/items/groups/` | `bulk_groups` | [inventory.views](inventory.views.md) `bulk_groups` | Standard users and managers |
| `/items/filters/` | `filter_save` | [inventory.views](inventory.views.md) `filter_save` | Everybody signed in |
| `/items/filters/<int:pk>/delete/` | `filter_delete` | [inventory.views](inventory.views.md) `filter_delete` | Everybody signed in |
| `/items/export/` | `export` | [inventory.views](inventory.views.md) `export` | Standard users and managers |
| `/items/import/` | `import` | [inventory.views](inventory.views.md) `import_page` | Standard users and managers |
| `/items/import/template/` | `import_template` | [inventory.views](inventory.views.md) `import_template` | Standard users and managers |
| `/items/<int:pk>/` | `item` | [inventory.views](inventory.views.md) `item_detail` | Everybody signed in |
| `/items/<int:pk>/edit/` | `item_edit` | [inventory.views](inventory.views.md) `item_edit` | Standard users and managers |
| `/items/<int:pk>/stock/` | `item_adjust` | [inventory.views](inventory.views.md) `item_adjust` | Standard users and managers |
| `/items/<int:pk>/condition/` | `item_condition` | [inventory.views](inventory.views.md) `item_condition` | Standard users and managers |
| `/items/<int:pk>/move/` | `item_move` | [inventory.views](inventory.views.md) `item_move` | Standard users and managers |
| `/items/<int:pk>/split/` | `item_split` | [inventory.views](inventory.views.md) `item_split` | Standard users and managers |
| `/items/<int:pk>/archive/` | `item_archive` | [inventory.views](inventory.views.md) `item_archive` | Standard users and managers |
| `/items/<int:pk>/delete/` | `item_delete` | [inventory.views](inventory.views.md) `item_delete` | Standard users and managers |
| `/items/<int:pk>/files/` | `attachment_add` | [inventory.views](inventory.views.md) `attachment_add` | Standard users and managers |
| `/files/<int:pk>/` | `attachment` | [inventory.views](inventory.views.md) `attachment_file` | Everybody signed in |
| `/files/<int:pk>/delete/` | `attachment_delete` | [inventory.views](inventory.views.md) `attachment_delete` | Standard users and managers |
| `/manage/categories/` | `categories` | [inventory.views](inventory.views.md) `categories` | Standard users and managers |
| `/manage/categories/new/` | `category_new` | [inventory.views](inventory.views.md) `category_form` | Standard users and managers |
| `/manage/categories/<int:pk>/` | `category_edit` | [inventory.views](inventory.views.md) `category_form` | Standard users and managers |
| `/manage/groups/` | `groups` | [inventory.views](inventory.views.md) `groups` | Standard users and managers |
| `/manage/groups/new/` | `group_new` | [inventory.views](inventory.views.md) `group_form` | Standard users and managers |
| `/manage/groups/<int:pk>/` | `group_edit` | [inventory.views](inventory.views.md) `group_form` | Standard users and managers |
| `/logos/<int:pk>/` | `logo` | [inventory.views](inventory.views.md) `logo` | Everybody signed in |
| `/manage/packs/` | `packs` | [inventory.pack_views](inventory.pack_views.md) `listing` | Standard users and managers |
| `/manage/packs/new/` | `pack_new` | [inventory.pack_views](inventory.pack_views.md) `new_list` | Standard users and managers |
| `/manage/packs/add/` | `pack_add` | [inventory.pack_views](inventory.pack_views.md) `add` | Standard users and managers |
| `/manage/packs/logos/` | `pack_logos` | [inventory.pack_views](inventory.pack_views.md) `add_logos` | Standard users and managers |
| `/manage/packs/share/` | `pack_share` | [inventory.pack_views](inventory.pack_views.md) `share` | Standard users and managers |
| `/manage/pack/<slug:slug>/` | `pack` | [inventory.pack_views](inventory.pack_views.md) `detail` | Standard users and managers |
| `/manage/pack/<slug:slug>/download/` | `pack_download` | [inventory.pack_views](inventory.pack_views.md) `download` | Standard users and managers |
| `/manage/pack/<slug:slug>/remove/` | `pack_remove` | [inventory.pack_views](inventory.pack_views.md) `remove` | Standard users and managers |
| `/manage/locations/` | `locations` | [inventory.location_views](inventory.location_views.md) `locations` | Standard users and managers |
| `/manage/locations/new/` | `location_new` | [inventory.location_views](inventory.location_views.md) `location_new` | Standard users and managers |
| `/manage/locations/together/` | `locations_together` | [inventory.location_views](inventory.location_views.md) `together` | Standard users and managers |
| `/manage/locations/undo/` | `locations_undo` | [inventory.location_views](inventory.location_views.md) `locations_undo` | Standard users and managers |
| `/manage/locations/<int:pk>/` | `location_edit` | [inventory.location_views](inventory.location_views.md) `location_edit` | Standard users and managers |
| `/manage/locations/<int:pk>/items/` | `location_items` | [inventory.location_views](inventory.location_views.md) `location_items` | Standard users and managers |
| `/models/<int:pk>/settings/` | `model_setup` | [inventory.template_views](inventory.template_views.md) `model_setup` | Standard users and managers |
| `/manage/templates/` | `templates` | [inventory.template_views](inventory.template_views.md) `listing` | Managers |
| `/manage/templates/new/` | `template_new` | [inventory.template_views](inventory.template_views.md) `template_form` | Managers |
| `/manage/templates/<int:pk>/` | `template_edit` | [inventory.template_views](inventory.template_views.md) `template_form` | Managers |
| `/manage/templates/<int:pk>/picture/` | `template_image` | [inventory.template_views](inventory.template_views.md) `template_image` | Standard users and managers |
| `/manage/templates/<int:pk>/action/` | `template_action` | [inventory.template_views](inventory.template_views.md) `template_action` | Managers |
| `/manage/<str:kind>/<int:pk>/action/` | `entry_action` | [inventory.views](inventory.views.md) `entry_action` | Standard users and managers |

## documents

| Address | Name | View | Who |
| --- | --- | --- | --- |
| `/items/pick/` | `pick` | [documents.views](documents.views.md) `pick` | Standard users and managers |
| `/report/` | `report` | [documents.views](documents.views.md) `report` | Standard users and managers |
| `/report/who-has-what/` | `holders_report` | [documents.views](documents.views.md) `holders_report` | Managers |
| `/attention/shopping/` | `shopping_list` | [documents.views](documents.views.md) `shopping_list` | Standard users and managers |
| `/attention/shopping/csv/` | `shopping_csv` | [documents.views](documents.views.md) `shopping_csv` | Standard users and managers |
| `/report/sent/` | `sent` | [documents.views](documents.views.md) `sent` | Standard users and managers |
| `/labels/` | `labels` | [documents.views](documents.views.md) `labels` | Standard users and managers |
| `/documents/<uuid:pk>/` | `document` | [documents.views](documents.views.md) `pdf` | Everybody signed in |
| `/documents/<uuid:pk>/page/<int:number>/` | `document_page` | [documents.views](documents.views.md) `page` | Everybody signed in |
| `/documents/<uuid:pk>/send/` | `send` | [documents.views](documents.views.md) `send` | Standard users and managers |
