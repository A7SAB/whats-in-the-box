---
generated: true
kind: module
app: core
tags: [code/module]
---

# core.web

Small helpers shared by the views.

File: `src/core/web.py`, 46 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `needs(*capabilities)` | Allow a view only to people holding at least one of these capabilities. | [accounts.views](accounts.views.md), [audit.views](audit.views.md), [core.views](core.views.md), [documents.views](documents.views.md), [inventory.adding](inventory.adding.md), [inventory.editing](inventory.editing.md), [inventory.location_views](inventory.location_views.md), [inventory.pack_views](inventory.pack_views.md), [inventory.template_views](inventory.template_views.md), [inventory.views](inventory.views.md) | 9 |
| `apply_errors(form, exc)` | Show a service's ValidationError on the form it came from. | [accounts.views](accounts.views.md), [documents.views](documents.views.md), [inventory.adding](inventory.adding.md), [inventory.editing](inventory.editing.md), [inventory.pack_views](inventory.pack_views.md), [inventory.scan](inventory.scan.md), [inventory.template_views](inventory.template_views.md), [inventory.views](inventory.views.md) | 23 |
| `attempt(request, function, *args, success='', **kwargs)` | Call a service from a button press and report the outcome as a message. | [accounts.views](accounts.views.md), [core.views](core.views.md), [inventory.scan](inventory.scan.md), [inventory.template_views](inventory.template_views.md), [inventory.views](inventory.views.md) | 32 |
| `paginate(request, queryset, size)` |  | [audit.views](audit.views.md), [inventory.views](inventory.views.md) | 45 |


## Connections

- **Uses:** nothing else in the project
- **Used by:** [accounts.views](accounts.views.md), [audit.views](audit.views.md), [core.views](core.views.md), [documents.views](documents.views.md), [inventory.adding](inventory.adding.md), [inventory.editing](inventory.editing.md), [inventory.location_views](inventory.location_views.md), [inventory.pack_views](inventory.pack_views.md), [inventory.scan](inventory.scan.md), [inventory.template_views](inventory.template_views.md), [inventory.views](inventory.views.md)
