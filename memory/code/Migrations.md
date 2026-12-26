---
generated: true
kind: overview
tags: [code/overview]
---

# Migrations

Changes to the database, in the order in which they run. They run by themselves when the application starts.

## core

| Migration | Why | Operations |
| --- | --- | --- |
| `0001_initial` |  | CreateModel, swappable_dependency |
| `0002_sitesettings_email_domains` |  | AddField |
| `0003_sitesettings_logo_alter_sitesettings_site_name_and_more` |  | AddField, AlterField, CreateModel, swappable_dependency |
| `0004_serials_and_label_codes` |  | AddField |
| `0005_address` |  | AddField, AlterField |
| `0006_label_setting_text` |  | AlterField |
| `0007_full_restore` |  | AlterField |

## accounts

| Migration | Why | Operations |
| --- | --- | --- |
| `0001_initial` |  | AddConstraint, AddField, CreateModel |
| `0002_wider_standard_user` | Give the built-in roles their 1.1 permissions on installations made with 1.0. | RunPython |
| `0003_labels_and_reports` | New permissions for the built-in roles that already did the matching work. | RunPython |
| `0004_who_has_what` | Who may see who has what, for roles that exist already. | RunPython |
| `0005_templates` | Who may manage templates, for roles that exist already. | RunPython |

## audit

| Migration | Why | Operations |
| --- | --- | --- |
| `0001_initial` |  | CreateModel, swappable_dependency |
| `0002_append_only` | Make the audit log append-only inside the database itself. | RunSQL |

## inventory

| Migration | Why | Operations |
| --- | --- | --- |
| `0001_initial` |  | AddConstraint, AddIndex, CreateModel, swappable_dependency |
| `0002_defaults` | Default categories, each with a "General" group so items can be added at once. | RunPython |
| `0003_types_pictures_loans` |  | AddConstraint, AddField, AddIndex, CreateModel, swappable_dependency |
| `0004_type_defaults` | The built-in object types. Existing items become “General item”. | RunPython |
| `0005_type_required` |  | AlterField |
| `0006_serials_and_label_codes` |  | AddField, AlterField |
| `0007_fill_codes_and_serial_rules` | Every location gets its own label code, and categories take over the serial number rule. | RunPython |
| `0008_label_code_unique` |  | AlterField |
| `0009_models_and_pieces` |  | AddConstraint, AddField, AddIndex, AlterField, CreateModel, RemoveConstraint |
| `0010_upgrade_to_models` | Combine matching items under one model, and free the groups. See inventory/upgrade_to_1_4.py. | RunPython |
| `0011_remove_object_types` |  | AddConstraint, AlterField, AlterModelOptions, DeleteModel, RemoveField, RemoveIndex |
| `0012_location_levels` |  | AddConstraint, AddField, AlterField, AlterModelOptions, RemoveConstraint, swappable_dependency |
| `0013_packs` |  | AddConstraint, AddField, AlterField, CreateModel, swappable_dependency |
| `0014_who_has_what` |  | AddField, AlterField, swappable_dependency |
| `0015_item_label_codes` | Every item gets a label code, so that its label can be read without signing in. | AddField, AlterField, RunPython |
| `0016_modular_items` |  | AddConstraint, AddField, AddIndex, CreateModel, swappable_dependency |
| `0017_ready_templates` | The templates that a new installation starts with. See inventory/ready_templates.py. | RunPython |
| `0018_empty_models_to_templates` | Models that nobody ever had become templates. See inventory/upgrade_to_1_7.py. | RunPython |
| `0019_versions_always_asked` | What makes versions was always asked. Now it can be optional, so what is here says that it isn't. | RunPython |
| `0020_own_choices` | Each model gets its own list of choices for an attribute. See inventory/own_choices.py. | AddField, RemoveField, RunPython |
| `0021_with_their_owner` | People don't take their own things any more, and somebody can get a thing straight from its owner. | AlterField, RunPython |

## documents

| Migration | Why | Operations |
| --- | --- | --- |
| `0001_initial` |  | CreateModel, swappable_dependency |
