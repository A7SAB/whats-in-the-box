---
generated: true
kind: module
app: core
tags: [code/module]
---

# core.address

The names and addresses this server answers to.

SITE_HOST in .env always works, so a mistake in the settings can't lock anyone out.
Administrators choose the main address, and others that also work, in the browser.

File: `src/core/address.py`, 69 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `clean_host(text)` | “https://Inventory.example.com/” becomes “inventory.example.com”. | [core.forms](core.forms.md) | 15 |
| `split_hosts(text)` |  | [core.forms](core.forms.md), [core.views](core.views.md) | 37 |
| `is_ip(host)` |  | [core.views](core.views.md), [documents.views](documents.views.md) | 41 |
| `main_host()` |  | [core.views](core.views.md), [documents.views](documents.views.md) | 49 |
| `known_hosts()` |  | [core.middleware](core.middleware.md), [core.views](core.views.md) | 55 |
| `url_for(host)` |  | [core.middleware](core.middleware.md), [core.views](core.views.md) | 63 |
| `public_url()` | The address on QR labels. | [core.middleware](core.middleware.md), [core.views](core.views.md), [documents.views](documents.views.md) | 67 |


## Connections

- **Uses:** [core.models](core.models.md)
- **Used by:** [core.forms](core.forms.md), [core.middleware](core.middleware.md), [core.views](core.views.md), [documents.views](documents.views.md)
- **Tests that touch it:** [tests.test_places_and_address](tests.test_places_and_address.md)
