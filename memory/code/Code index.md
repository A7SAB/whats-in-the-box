---
generated: true
kind: overview
version: 1.6.1
tags: [code/overview]
---

# Code index

Made from version **1.6.1**, commit a34cf56, 2026-12-24. Run `python memory/refresh.py` after the code changes.

## Overviews

- [Addresses](Addresses.md)
- [Capabilities](Capabilities.md)
- [Audit actions](Audit%20actions.md)
- [Templates](Templates.md)
- [Migrations](Migrations.md)
- [Ready-made packs](Ready-made%20packs.md)

## core

- [core.actor](core.actor.md): Who is doing something, and from where.
- [core.address](core.address.md): The names and addresses this server answers to.
- [core.appearance](core.appearance.md): Colour themes, typefaces and text sizes.
- [core.archives](core.archives.md): Two partial backups, next to the complete one in core.backups.
- [core.backups](core.backups.md): Backing up and restoring the database together with uploaded files.
- [core.context](core.context.md): no description in the file
- [core.forms](core.forms.md): no description in the file
- [core.health](core.health.md): Checks used by `inventoryctl health`.
- [core.management.commands.build_assets](core.management.commands.build_assets.md): Developer command: rebuild themes.css, fonts.css and icons.svg from their sources.
- [core.management.commands.ctl](core.management.commands.ctl.md): The administrative command line, normally started through ./inventoryctl.
- [core.management.commands.run_scheduler](core.management.commands.run_scheduler.md): A small loop that runs backups and housekeeping. Runs in its own container.
- [core.middleware](core.middleware.md): no description in the file
- [core.models](core.models.md): no description in the file
- [core.templatetags.ui](core.templatetags.ui.md): no description in the file
- [core.views](core.views.md): no description in the file
- [core.web](core.web.md): Small helpers shared by the views.
- Tables: [SiteSettings](Table%20SiteSettings.md), [BackupJob](Table%20BackupJob.md), [RestoreJob](Table%20RestoreJob.md)

## accounts

- [accounts.backends](accounts.backends.md): no description in the file
- [accounts.capabilities](accounts.capabilities.md): The complete list of things a person can be allowed to do.
- [accounts.devices](accounts.devices.md): Staying signed in on a phone, so that scanning a box doesn't mean typing a password.
- [accounts.forms](accounts.forms.md): no description in the file
- [accounts.middleware](accounts.middleware.md): Session lifetime, remembered devices, forced password changes and mandatory two-step sign-in.
- [accounts.models](accounts.models.md): no description in the file
- [accounts.services](accounts.services.md): Rules for users, roles and permissions, shared by the browser and the CLI.
- [accounts.throttle](accounts.throttle.md): Brute-force protection for the sign-in form and for two-step codes.
- [accounts.twofactor](accounts.twofactor.md): TOTP two-step sign-in, working entirely offline.
- [accounts.validators](accounts.validators.md): no description in the file
- [accounts.views](accounts.views.md): no description in the file
- Tables: [Capability](Table%20Capability.md), [Role](Table%20Role.md), [User](Table%20User.md), [RecoveryCode](Table%20RecoveryCode.md), [Device](Table%20Device.md), [LoginThrottle](Table%20LoginThrottle.md)

## audit

- [audit.log](audit.log.md): Writing to the audit log.
- [audit.models](audit.models.md): no description in the file
- [audit.views](audit.views.md): no description in the file
- Tables: [AuditEvent](Table%20AuditEvent.md)

## inventory

- [inventory.csv_io](inventory.csv_io.md): CSV import and export.
- [inventory.forms](inventory.forms.md): no description in the file
- [inventory.icons](inventory.icons.md): Lucide icons, all of them in static/icons.svg.
- [inventory.models](inventory.models.md): no description in the file
- [inventory.pack_views](inventory.pack_views.md): Pages for packs: ready-made lists and logos that people can add, take over and share.
- [inventory.packs](inventory.packs.md): Packs: logos for categories, and ready-made lists of categories, groups, models and places.
- [inventory.places](inventory.places.md): Putting rooms, cabinets and what is in them in order for lists and suggestions.
- [inventory.scan](inventory.scan.md): What opens when someone scans the QR label on a box, drawer or shelf.
- [inventory.search](inventory.search.md): Finding items and models. Every word must match somewhere, and every filter must hold.
- [inventory.services](inventory.services.md): Everything that changes the inventory.
- [inventory.upgrade_to_1_4](inventory.upgrade_to_1_4.md): Turning a 1.2 or 1.3 inventory into models and pieces.
- [inventory.uploads](inventory.uploads.md): Checking uploaded files by their content, never by their name.
- [inventory.views](inventory.views.md): no description in the file
- Tables: [Pack](Table%20Pack.md), [Logo](Table%20Logo.md), [Category](Table%20Category.md), [CategoryField](Table%20CategoryField.md), [Group](Table%20Group.md), [Location](Table%20Location.md), [Product](Table%20Product.md), [Item](Table%20Item.md), [Stock](Table%20Stock.md), [Attachment](Table%20Attachment.md), [Loan](Table%20Loan.md), [SavedFilter](Table%20SavedFilter.md)

## documents

- [documents.forms](documents.forms.md): no description in the file
- [documents.management.commands.run_mailer](documents.management.commands.run_mailer.md): Delivers queued emails. Runs in its own container, the only one with a way out.
- [documents.models](documents.models.md): no description in the file
- [documents.paper](documents.paper.md): Everything about fitting labels on A4. All sizes are in millimetres.
- [documents.render](documents.render.md): Turning templates into A4 PDFs, and PDF pages into pictures for the preview.
- [documents.reports](documents.reports.md): Working out what goes into a report. The layout itself is in templates/pdf/report.html.
- [documents.services](documents.services.md): Making documents and sending them.
- [documents.views](documents.views.md): no description in the file
- Tables: [Document](Table%20Document.md), [OutgoingEmail](Table%20OutgoingEmail.md)

## config

- [config.env](config.env.md): Read configuration from the environment or from protected secret files.
- [config.gunicorn](config.gunicorn.md): Application server settings. Two workers with threads suit a branch-sized load.
- [config.settings](config.settings.md): Settings for the Branch Inventory application.

## Tests

- [tests.helpers](tests.helpers.md)
- [tests.test_access](tests.test_access.md)
- [tests.test_admin_pages](tests.test_admin_pages.md)
- [tests.test_archives](tests.test_archives.md)
- [tests.test_auth](tests.test_auth.md)
- [tests.test_documents](tests.test_documents.md)
- [tests.test_inventory](tests.test_inventory.md)
- [tests.test_labels_in_public](tests.test_labels_in_public.md)
- [tests.test_models_and_loans](tests.test_models_and_loans.md)
- [tests.test_packs](tests.test_packs.md)
- [tests.test_places_and_address](tests.test_places_and_address.md)
- [tests.test_system](tests.test_system.md)
- [tests.test_upgrade](tests.test_upgrade.md)
- [tests.test_who_has_what](tests.test_who_has_what.md)
