---
generated: true
kind: overview
tags: [code/overview]
---

# Templates

The pages, in `src/templates`. `pdf/` holds the layouts of printed documents.

| Template | Inside | Includes | Used by |
| --- | --- | --- | --- |
| `account/devices.html` | `base.html` |  | [accounts.views](accounts.views.md) |
| `account/password.html` | `base.html` | `partials/form_errors.html` | [accounts.views](accounts.views.md) |
| `account/recovery_codes.html` | `base.html` |  | [accounts.views](accounts.views.md) |
| `account/two_factor_on.html` | `base.html` | `partials/form_errors.html` | [accounts.views](accounts.views.md) |
| `account/two_factor_setup.html` | `base.html` | `partials/form_errors.html` | [accounts.views](accounts.views.md) |
| `appearance.html` | `base.html` |  | [core.views](core.views.md) |
| `auth/code.html` | `auth/frame.html` | `partials/form_errors.html` | [accounts.views](accounts.views.md) |
| `auth/confirm.html` | `auth/frame.html` | `partials/form_errors.html` | [accounts.views](accounts.views.md) |
| `auth/frame.html` | `base.html` |  |  |
| `auth/login.html` | `auth/frame.html` | `partials/form_errors.html` | [accounts.views](accounts.views.md) |
| `base.html` |  | `partials/messages.html` |  |
| `dashboard.html` | `base.html` |  | [core.views](core.views.md) |
| `documents/holders_report.html` | `base.html` | `documents/preview.html`, `documents/send_panel.html`, `partials/form_errors.html` | [documents.views](documents.views.md) |
| `documents/labels.html` | `base.html` | `documents/preview.html`, `partials/form_errors.html` | [documents.views](documents.views.md) |
| `documents/preview.html` |  |  |  |
| `documents/report.html` | `base.html` | `documents/preview.html`, `documents/send_panel.html`, `partials/form_errors.html` | [documents.views](documents.views.md) |
| `documents/send.html` | `base.html` | `partials/form_errors.html` | [documents.views](documents.views.md) |
| `documents/send_panel.html` |  |  |  |
| `documents/sent.html` | `base.html` |  | [documents.views](documents.views.md) |
| `documents/shopping.html` | `base.html` | `documents/preview.html`, `documents/send_panel.html` | [documents.views](documents.views.md) |
| `error.html` | `auth/frame.html` |  | [core.views](core.views.md) |
| `inventory/ask.html` |  |  |  |
| `inventory/attention.html` | `base.html` | `inventory/attention_what.html`, `inventory/where.html`, `partials/tag.html` | [inventory.attention](inventory.attention.md) |
| `inventory/attention_what.html` |  |  |  |
| `inventory/bulk_groups.html` | `base.html` | `partials/form_errors.html` | [inventory.views](inventory.views.md) |
| `inventory/catalogue.html` | `base.html` | `inventory/kind_facts.html`, `inventory/piece_facts.html`, `inventory/sort_head.html`, `inventory/where.html`, `partials/pages.html`, `partials/tag.html` | [inventory.views](inventory.views.md) |
| `inventory/detail_row.html` |  |  |  |
| `inventory/detail_rows.html` |  | `inventory/detail_row.html` |  |
| `inventory/given.html` | `base.html` | `inventory/loan_row.html` | [inventory.views](inventory.views.md) |
| `inventory/group_fields.html` |  |  |  |
| `inventory/import.html` | `base.html` |  | [inventory.views](inventory.views.md) |
| `inventory/item.html` | `base.html` | `inventory/item_alert.html`, `inventory/item_condition.html`, `inventory/item_labels.html`, `inventory/loan_row.html`, `inventory/model_facts.html`, `inventory/model_links.html`, `manage/events.html`, `partials/tag.html` | [inventory.views](inventory.views.md) |
| `inventory/item_alert.html` |  |  |  |
| `inventory/item_condition.html` |  |  |  |
| `inventory/item_delete.html` | `base.html` |  | [inventory.views](inventory.views.md) |
| `inventory/item_edit.html` | `base.html` | `inventory/group_fields.html`, `inventory/item_condition.html`, `inventory/item_own.html`, `inventory/own_fields.html`, `inventory/owner_fields.html`, `inventory/shared_fields.html`, `inventory/stock_fields.html`, `inventory/tiles.html`, `partials/form_errors.html` | [inventory.views](inventory.views.md) |
| `inventory/item_form.html` | `base.html` | `inventory/ask.html`, `inventory/detail_rows.html`, `inventory/stock_fields.html`, `partials/form_errors.html` | [inventory.adding](inventory.adding.md) |
| `inventory/item_labels.html` |  |  |  |
| `inventory/item_own.html` |  |  |  |
| `inventory/item_pick.html` | `base.html` |  | [inventory.adding](inventory.adding.md) |
| `inventory/kind_facts.html` |  |  |  |
| `inventory/loan_buttons.html` |  |  |  |
| `inventory/loan_row.html` |  | `inventory/loan_buttons.html`, `partials/tag.html` |  |
| `inventory/loans.html` | `base.html` | `inventory/loan_row.html` | [inventory.views](inventory.views.md) |
| `inventory/mine.html` | `base.html` | `inventory/loan_row.html`, `inventory/own_row.html` | [inventory.views](inventory.views.md) |
| `inventory/model.html` | `base.html` | `inventory/item_alert.html`, `inventory/item_condition.html`, `inventory/kind_facts.html`, `inventory/model_facts.html`, `inventory/model_links.html`, `inventory/piece_facts.html`, `inventory/where.html`, `manage/events.html` | [inventory.views](inventory.views.md) |
| `inventory/model_combine.html` | `base.html` |  | [inventory.views](inventory.views.md) |
| `inventory/model_delete.html` | `base.html` |  | [inventory.views](inventory.views.md) |
| `inventory/model_facts.html` |  |  |  |
| `inventory/model_form.html` | `base.html` | `inventory/detail_rows.html`, `inventory/shared_fields.html`, `inventory/tiles.html`, `partials/form_errors.html` | [inventory.editing](inventory.editing.md) |
| `inventory/model_links.html` |  |  |  |
| `inventory/model_serials.html` | `base.html` |  | [inventory.views](inventory.views.md) |
| `inventory/model_setup.html` | `base.html` | `inventory/setup_fields.html` | [inventory.template_views](inventory.template_views.md) |
| `inventory/model_version.html` | `base.html` | `partials/form_errors.html` | [inventory.views](inventory.views.md) |
| `inventory/own_fields.html` |  |  |  |
| `inventory/own_row.html` |  | `inventory/where.html` |  |
| `inventory/owner_fields.html` |  |  |  |
| `inventory/pass.html` | `base.html` | `inventory/take_fields.html`, `partials/form_errors.html` | [inventory.views](inventory.views.md) |
| `inventory/personal.html` | `base.html` | `inventory/own_row.html` | [inventory.views](inventory.views.md) |
| `inventory/piece_facts.html` |  |  |  |
| `inventory/return.html` | `base.html` | `partials/form_errors.html`, `partials/place_names.html`, `partials/tag.html` | [inventory.views](inventory.views.md) |
| `inventory/setup_attribute.html` |  | `inventory/setup_tools.html` |  |
| `inventory/setup_condition.html` |  | `inventory/setup_tools.html` |  |
| `inventory/setup_fields.html` |  | `inventory/setup_attribute.html`, `inventory/setup_condition.html`, `inventory/setup_lock.html` |  |
| `inventory/setup_lock.html` |  |  |  |
| `inventory/setup_tools.html` |  |  |  |
| `inventory/shared_fields.html` |  |  |  |
| `inventory/sort_head.html` |  |  |  |
| `inventory/stock_fields.html` |  | `inventory/stock_row.html`, `partials/place_names.html` |  |
| `inventory/stock_row.html` |  |  |  |
| `inventory/take.html` | `base.html` | `inventory/take_fields.html`, `partials/form_errors.html`, `partials/tag.html` | [inventory.views](inventory.views.md) |
| `inventory/take_fields.html` |  |  |  |
| `inventory/tiles.html` |  |  |  |
| `inventory/where.html` |  | `partials/tag.html` |  |
| `manage/audit.html` | `manage/base.html` | `manage/deltas.html`, `partials/pages.html` | [audit.views](audit.views.md) |
| `manage/backups.html` | `manage/base.html` |  | [core.views](core.views.md) |
| `manage/base.html` | `base.html` |  |  |
| `manage/categories.html` | `manage/base.html` | `manage/entry_buttons.html`, `manage/template_row.html` | [inventory.views](inventory.views.md) |
| `manage/category_form.html` | `manage/base.html` | `manage/detail_row.html`, `partials/form_errors.html` | [inventory.views](inventory.views.md) |
| `manage/deltas.html` |  |  |  |
| `manage/detail_row.html` |  |  |  |
| `manage/entry_buttons.html` |  |  |  |
| `manage/events.html` |  | `manage/deltas.html` |  |
| `manage/group_form.html` | `manage/base.html` | `partials/form_errors.html` | [inventory.views](inventory.views.md) |
| `manage/groups.html` | `manage/base.html` | `manage/entry_buttons.html` | [inventory.views](inventory.views.md) |
| `manage/location_edit.html` | `manage/base.html` | `manage/location_problem.html` | [inventory.location_views](inventory.location_views.md) |
| `manage/location_gone.html` | `manage/base.html` | `manage/location_problem.html`, `partials/where.html` |  |
| `manage/location_items.html` | `manage/base.html` | `partials/just_done.html` | [inventory.location_views](inventory.location_views.md) |
| `manage/location_items_move.html` | `manage/base.html` | `manage/location_problem.html`, `partials/where.html` | [inventory.location_views](inventory.location_views.md) |
| `manage/location_move.html` | `manage/base.html` | `manage/location_problem.html`, `partials/where.html` |  |
| `manage/location_new.html` | `manage/base.html` | `manage/location_problem.html`, `partials/where.html` | [inventory.location_views](inventory.location_views.md) |
| `manage/location_problem.html` |  |  |  |
| `manage/location_row.html` |  |  |  |
| `manage/locations.html` | `manage/base.html` | `manage/location_row.html`, `partials/just_done.html` | [inventory.location_views](inventory.location_views.md) |
| `manage/pack.html` | `manage/base.html` | `manage/pack_brands.html` | [inventory.pack_views](inventory.pack_views.md) |
| `manage/pack_brands.html` |  |  |  |
| `manage/pack_card.html` |  |  |  |
| `manage/pack_list.html` | `manage/base.html` | `partials/form_errors.html` | [inventory.pack_views](inventory.pack_views.md) |
| `manage/packs.html` | `manage/base.html` | `manage/pack_brands.html`, `manage/pack_card.html` | [inventory.pack_views](inventory.pack_views.md) |
| `manage/permissions.html` |  |  |  |
| `manage/restore.html` | `manage/base.html` |  | [core.views](core.views.md) |
| `manage/role_form.html` | `manage/base.html` | `manage/permissions.html`, `partials/form_errors.html` | [accounts.views](accounts.views.md) |
| `manage/roles.html` | `manage/base.html` |  | [accounts.views](accounts.views.md) |
| `manage/settings.html` | `manage/base.html` | `partials/form_errors.html` | [core.views](core.views.md) |
| `manage/template_form.html` | `manage/base.html` | `inventory/setup_fields.html`, `partials/form_errors.html` | [inventory.template_views](inventory.template_views.md) |
| `manage/template_row.html` |  |  |  |
| `manage/user_form.html` | `manage/base.html` | `manage/permissions.html`, `partials/form_errors.html` | [accounts.views](accounts.views.md) |
| `manage/users.html` | `manage/base.html` |  | [accounts.views](accounts.views.md) |
| `partials/field.html` |  |  | [core.templatetags.ui](core.templatetags.ui.md) |
| `partials/form_errors.html` |  |  |  |
| `partials/just_done.html` |  |  |  |
| `partials/messages.html` |  |  |  |
| `partials/pages.html` |  |  |  |
| `partials/place_names.html` |  |  |  |
| `partials/tag.html` |  |  |  |
| `partials/where.html` |  |  |  |
| `pdf/labels.html` |  |  | [documents.services](documents.services.md) |
| `pdf/report.html` |  |  | [documents.services](documents.services.md) |
| `pdf/strips.html` |  |  | [documents.services](documents.services.md) |
| `scan/label_row.html` |  | `inventory/item_labels.html` |  |
| `scan/loan_row.html` |  |  |  |
| `scan/matches.html` |  | `scan/label_row.html`, `scan/loan_row.html`, `scan/row.html` | [inventory.scan](inventory.scan.md) |
| `scan/place.html` | `base.html` | `inventory/item_condition.html`, `inventory/take_fields.html`, `partials/form_errors.html`, `scan/label_row.html`, `scan/loan_row.html`, `scan/matches.html`, `scan/row.html` | [inventory.scan](inventory.scan.md) |
| `scan/public.html` | `base.html` |  | [inventory.scan](inventory.scan.md) |
| `scan/public_item.html` | `base.html` | `partials/tag.html` | [inventory.scan](inventory.scan.md) |
| `scan/row.html` |  |  |  |
