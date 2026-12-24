---
generated: true
kind: table
app: core
tags: [code/table]
---

# Table SiteSettings

The one row of settings that administrators can change in the browser.

Defined in [core.models](core.models.md), line 14.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `id` | PositiveSmallIntegerField |  | `default=1` |
| `site_name` | CharField |  | `max_length=60, default="What's in the Box"` |
| `logo` | FileField |  | `blank=True` |
| `address` | CharField |  | `max_length=253, blank=True` |
| `other_addresses` | CharField |  | `max_length=1000, blank=True` |
| `default_theme` | CharField |  | `max_length=20, default='racking'` |
| `default_mode` | CharField |  | `max_length=10, default='auto'` |
| `default_font` | CharField |  | `max_length=20, default='barlow'` |
| `default_text_size` | CharField |  | `max_length=10, default='normal'` |
| `default_density` | CharField |  | `max_length=12, default='comfortable'` |
| `allow_personal_appearance` | BooleanField |  | `default=True` |
| `public_labels` | BooleanField |  | `default=True` |
| `low_stock_enabled` | BooleanField |  | `default=True` |
| `page_size` | PositiveSmallIntegerField |  | `default=25` |
| `unsorted_group` | ForeignKey | [Group](Table%20Group.md) | `null=True, blank=True, SET_NULL` |
| `remember_days` | PositiveSmallIntegerField |  | `default=30` |
| `email_domains` | CharField |  | `max_length=300, blank=True` |
| `session_idle_minutes` | PositiveSmallIntegerField |  | `default=30` |
| `require_admin_2fa` | BooleanField |  | `default=False` |
| `backup_enabled` | BooleanField |  | `default=True` |
| `backup_hour` | PositiveSmallIntegerField |  | `default=2` |
| `backup_retention_days` | PositiveSmallIntegerField |  | `default=30` |
| `backup_keep_minimum` | PositiveSmallIntegerField |  | `default=7` |

## Properties and methods

- `load`: see the code
