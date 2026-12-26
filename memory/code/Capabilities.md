---
generated: true
kind: overview
tags: [code/overview]
---

# Capabilities

Everything that a person can be allowed to do, from [accounts.capabilities](accounts.capabilities.md). Looking and searching need none of them.

| Code | Area | What it allows | Checked in |
| --- | --- | --- | --- |
| `boxes.use` | Inventory | Put, take and check by scanning a QR label | [inventory.scan](inventory.scan.md), [inventory.services](inventory.services.md), [inventory.views](inventory.views.md) |
| `items.add` | Inventory | Add items | [inventory.adding](inventory.adding.md), [inventory.packs](inventory.packs.md), [inventory.scan](inventory.scan.md), [inventory.services](inventory.services.md), [inventory.setups](inventory.setups.md), [inventory.template_views](inventory.template_views.md), [inventory.views](inventory.views.md) |
| `items.edit` | Inventory | Edit item details, photos and files | [core.views](core.views.md), [inventory.adding](inventory.adding.md), [inventory.editing](inventory.editing.md), [inventory.packs](inventory.packs.md), [inventory.services](inventory.services.md), [inventory.setups](inventory.setups.md), [inventory.template_views](inventory.template_views.md), [inventory.views](inventory.views.md) |
| `stock.update` | Inventory | Change quantities and move stock | [inventory.arranging](inventory.arranging.md), [inventory.editing](inventory.editing.md), [inventory.location_views](inventory.location_views.md), [inventory.scan](inventory.scan.md), [inventory.services](inventory.services.md), [inventory.views](inventory.views.md) |
| `items.delete` | Inventory | Archive and delete items | [core.archives](core.archives.md), [inventory.services](inventory.services.md), [inventory.setups](inventory.setups.md), [inventory.views](inventory.views.md) |
| `inventory.import` | Inventory | Import from CSV | [inventory.csv_io](inventory.csv_io.md), [inventory.views](inventory.views.md) |
| `inventory.export` | Inventory | Make reports and export to CSV | [documents.services](documents.services.md), [documents.views](documents.views.md), [inventory.csv_io](inventory.csv_io.md), [inventory.pack_views](inventory.pack_views.md), [inventory.packs](inventory.packs.md), [inventory.views](inventory.views.md) |
| `reports.send` | Inventory | Send reports by email | [documents.services](documents.services.md), [documents.views](documents.views.md) |
| `labels.print` | Inventory | Print labels | [documents.services](documents.services.md), [documents.views](documents.views.md), [inventory.location_views](inventory.location_views.md), [inventory.views](inventory.views.md) |
| `catalogue.manage` | Inventory | Manage categories and groups | [core.views](core.views.md), [inventory.adding](inventory.adding.md), [inventory.csv_io](inventory.csv_io.md), [inventory.editing](inventory.editing.md), [inventory.forms](inventory.forms.md), [inventory.pack_views](inventory.pack_views.md), [inventory.packs](inventory.packs.md), [inventory.services](inventory.services.md), [inventory.setup_form](inventory.setup_form.md), [inventory.setups](inventory.setups.md), [inventory.template_views](inventory.template_views.md), [inventory.views](inventory.views.md) |
| `templates.manage` | Inventory | Manage templates, and change what they lock | [core.views](core.views.md), [inventory.adding](inventory.adding.md), [inventory.editing](inventory.editing.md), [inventory.forms](inventory.forms.md), [inventory.packs](inventory.packs.md), [inventory.services](inventory.services.md), [inventory.setup_form](inventory.setup_form.md), [inventory.setups](inventory.setups.md), [inventory.template_views](inventory.template_views.md), [inventory.views](inventory.views.md) |
| `locations.manage` | Inventory | Manage locations | [core.views](core.views.md), [inventory.adding](inventory.adding.md), [inventory.arranging](inventory.arranging.md), [inventory.location_views](inventory.location_views.md), [inventory.packs](inventory.packs.md), [inventory.services](inventory.services.md), [inventory.views](inventory.views.md) |
| `holders.view` | Inventory | See who has what, and what was given out | [core.views](core.views.md), [documents.services](documents.services.md), [documents.views](documents.views.md), [inventory.models](inventory.models.md), [inventory.views](inventory.views.md) |
| `holders.manage` | Inventory | Change owners, manage personal items, and close taken-out entries | [inventory.attention](inventory.attention.md), [inventory.editing](inventory.editing.md), [inventory.forms](inventory.forms.md), [inventory.scan](inventory.scan.md), [inventory.services](inventory.services.md), [inventory.views](inventory.views.md) |
| `users.manage` | Administration | Create, edit and deactivate users | [accounts.services](accounts.services.md), [accounts.views](accounts.views.md), [core.archives](core.archives.md), [core.views](core.views.md) |
| `roles.manage` | Administration | Manage roles and grant extra permissions | [accounts.forms](accounts.forms.md), [accounts.services](accounts.services.md), [accounts.views](accounts.views.md), [core.archives](core.archives.md), [core.views](core.views.md) |
| `audit.view` | Administration | View the audit log | [audit.views](audit.views.md), [core.views](core.views.md), [inventory.views](inventory.views.md) |
| `backups.manage` | Administration | Create and download backups | [core.archives](core.archives.md), [core.backups](core.backups.md), [core.views](core.views.md) |
| `settings.manage` | Administration | Change settings | [core.archives](core.archives.md), [core.views](core.views.md) |
