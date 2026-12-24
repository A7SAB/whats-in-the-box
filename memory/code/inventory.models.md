---
generated: true
kind: module
app: inventory
tags: [code/module]
---

# inventory.models

No description in the file. 21 functions and classes.

File: `src/inventory/models.py`, 535 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `trigram(table, field)` | An index that makes case-insensitive “contains” searches fast. |  | 20 |
| `attachment_path(instance, filename)` |  |  | 25 |
| `class ArchivableQuerySet(models.QuerySet)` |  |  | 30 |
| `class Need(models.TextChoices)` |  | [inventory.packs](inventory.packs.md), [inventory.search](inventory.search.md), [inventory.services](inventory.services.md) | 35 |
| [class Pack](Table%20Pack.md) | A pack that somebody added: logos, and lists to start from. The ones that come with the app are files. | [core.archives](core.archives.md), [inventory.pack_views](inventory.pack_views.md), [inventory.packs](inventory.packs.md), [inventory.views](inventory.views.md) | 41 |
| [class Logo](Table%20Logo.md) | A picture in a pack, for categories. It never changes: a newer version of a pack brings a new one. | [core.archives](core.archives.md), [inventory.forms](inventory.forms.md), [inventory.packs](inventory.packs.md), [inventory.views](inventory.views.md) | 58 |
| [class Category](Table%20Category.md) | The top level. It says what people are asked for, and whether things are followed piece by piece. | [core.archives](core.archives.md), [core.management.commands.ctl](core.management.commands.ctl.md), [core.views](core.views.md), [inventory.csv_io](inventory.csv_io.md), [inventory.forms](inventory.forms.md), [inventory.packs](inventory.packs.md), [inventory.scan](inventory.scan.md), [inventory.services](inventory.services.md), [inventory.views](inventory.views.md) | 74 |
| [class CategoryField](Table%20CategoryField.md) | An extra detail of every piece in one category, such as “MAC address” or “Warranty until”. | [core.archives](core.archives.md), [inventory.forms](inventory.forms.md), [inventory.packs](inventory.packs.md), [inventory.services](inventory.services.md) | 119 |
| [class Group](Table%20Group.md) | A free collection, such as “Spares” or “New branch kit”. It can hold things from any category. | [core.archives](core.archives.md), [core.management.commands.ctl](core.management.commands.ctl.md), [core.views](core.views.md), [inventory.csv_io](inventory.csv_io.md), [inventory.forms](inventory.forms.md), [inventory.packs](inventory.packs.md), [inventory.services](inventory.services.md), [inventory.views](inventory.views.md) | 156 |
| `new_code()` | The part of a QR label that can't be guessed: about 50 random bits. |  | 173 |
| [class Location](Table%20Location.md) | A place, from large to small: a room, a cabinet or rack in it, and a spot in that. | [core.archives](core.archives.md), [core.management.commands.ctl](core.management.commands.ctl.md), [documents.services](documents.services.md), [documents.views](documents.views.md), [inventory.csv_io](inventory.csv_io.md), [inventory.forms](inventory.forms.md), [inventory.packs](inventory.packs.md), [inventory.places](inventory.places.md), [inventory.scan](inventory.scan.md), [inventory.services](inventory.services.md), [inventory.views](inventory.views.md) | 178 |
| `class ProductQuerySet(models.QuerySet)` |  |  | 245 |
| [class Product](Table%20Product.md) | A model: what identical things have in common. “FortiGate 40F” is one, however many there are. | [core.archives](core.archives.md), [core.views](core.views.md), [inventory.csv_io](inventory.csv_io.md), [inventory.forms](inventory.forms.md), [inventory.packs](inventory.packs.md), [inventory.scan](inventory.scan.md), [inventory.search](inventory.search.md), [inventory.services](inventory.services.md), [inventory.views](inventory.views.md) | 266 |
| `class ItemQuerySet(ArchivableQuerySet)` |  |  | 312 |
| [class Item](Table%20Item.md) | What is really there: one piece with a number of its own, or a counted amount of a model. | [core.archives](core.archives.md), [core.management.commands.ctl](core.management.commands.ctl.md), [core.views](core.views.md), [documents.reports](documents.reports.md), [documents.services](documents.services.md), [inventory.csv_io](inventory.csv_io.md), [inventory.scan](inventory.scan.md), [inventory.search](inventory.search.md), [inventory.services](inventory.services.md), [inventory.views](inventory.views.md) | 336 |
| [class Stock](Table%20Stock.md) | How many of an item are at one location. Zero is kept: it remembers the usual place. | [core.archives](core.archives.md), [core.views](core.views.md), [inventory.csv_io](inventory.csv_io.md), [inventory.scan](inventory.scan.md), [inventory.search](inventory.search.md), [inventory.services](inventory.services.md), [inventory.views](inventory.views.md) | 406 |
| [class Attachment](Table%20Attachment.md) |  | [core.archives](core.archives.md), [inventory.services](inventory.services.md), [inventory.views](inventory.views.md) | 424 |
| `class LoanQuerySet(models.QuerySet)` |  |  | 448 |
| [class Loan](Table%20Loan.md) | Something that a person took or got. While it is out it isn't counted as stock. | [core.archives](core.archives.md), [core.views](core.views.md), [documents.reports](documents.reports.md), [inventory.scan](inventory.scan.md), [inventory.search](inventory.search.md), [inventory.services](inventory.services.md), [inventory.views](inventory.views.md) | 466 |
| [class SavedFilter](Table%20SavedFilter.md) | A combination of catalogue filters that someone uses often. Only they see it. | [inventory.forms](inventory.forms.md), [inventory.services](inventory.services.md), [inventory.views](inventory.views.md) | 522 |

Only used inside: `_from_product`.


## Connections

- **Uses:** [inventory.icons](inventory.icons.md)
- **Used by:** [core.archives](core.archives.md), [core.management.commands.ctl](core.management.commands.ctl.md), [core.views](core.views.md), [documents.reports](documents.reports.md), [documents.services](documents.services.md), [documents.views](documents.views.md), [inventory.csv_io](inventory.csv_io.md), [inventory.forms](inventory.forms.md), [inventory.pack_views](inventory.pack_views.md), [inventory.packs](inventory.packs.md), [inventory.places](inventory.places.md), [inventory.scan](inventory.scan.md), [inventory.search](inventory.search.md), [inventory.services](inventory.services.md), [inventory.views](inventory.views.md)
- **Tests that touch it:** [tests.helpers](tests.helpers.md), [tests.test_access](tests.test_access.md), [tests.test_admin_pages](tests.test_admin_pages.md), [tests.test_archives](tests.test_archives.md), [tests.test_documents](tests.test_documents.md), [tests.test_inventory](tests.test_inventory.md), [tests.test_labels_in_public](tests.test_labels_in_public.md), [tests.test_models_and_loans](tests.test_models_and_loans.md), [tests.test_packs](tests.test_packs.md), [tests.test_places_and_address](tests.test_places_and_address.md), [tests.test_system](tests.test_system.md), [tests.test_upgrade](tests.test_upgrade.md), [tests.test_who_has_what](tests.test_who_has_what.md)
