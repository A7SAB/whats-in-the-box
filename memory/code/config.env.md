---
generated: true
kind: module
app: config
tags: [code/module]
---

# config.env

Read configuration from the environment or from protected secret files.

File: `src/config/env.py`, 41 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `env(name, default='')` |  | [config.settings](config.settings.md) | 8 |
| `env_bool(name, default=False)` |  | [config.settings](config.settings.md) | 12 |
| `secret(name)` | Return a secret from the file named by NAME_FILE, or from NAME. | [config.settings](config.settings.md) | 17 |
| `optional_secret(name)` | Like secret(), but a missing or empty one is fine. | [config.settings](config.settings.md) | 36 |


## Connections

- **Uses:** nothing else in the project
- **Used by:** [config.settings](config.settings.md)
