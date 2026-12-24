---
generated: true
kind: module
app: accounts
tags: [code/module]
---

# accounts.forms

No description in the file. 11 functions and classes.

File: `src/accounts/forms.py`, 107 lines.

## What is in it

| Name | What it does | Used by | Line |
| --- | --- | --- | --- |
| `class LoginForm(forms.Form)` |  | [accounts.views](accounts.views.md) | 10 |
| `class ConfirmForm(forms.Form)` |  | [accounts.views](accounts.views.md) | 18 |
| `class CodeForm(forms.Form)` |  | [accounts.views](accounts.views.md) | 30 |
| `class PasswordChangeForm(forms.Form)` |  | [accounts.views](accounts.views.md) | 40 |
| `class ExtraCapabilitiesField(forms.MultipleChoiceField)` |  |  | 69 |
| `class UserForm(forms.Form)` |  | [accounts.views](accounts.views.md) | 76 |
| `class NewUserForm(UserForm)` |  | [accounts.views](accounts.views.md) | 90 |
| `class SetPasswordForm(forms.Form)` |  | [accounts.views](accounts.views.md) | 95 |
| `class RoleForm(forms.Form)` |  | [accounts.views](accounts.views.md) | 99 |
| `class PasswordOnlyForm(forms.Form)` |  | [accounts.views](accounts.views.md), [core.views](core.views.md) | 105 |

Only used inside: `_new_password`.


## Connections

- **Uses:** [accounts.capabilities](accounts.capabilities.md), [accounts.models](accounts.models.md)
- **Used by:** [accounts.views](accounts.views.md), [core.views](core.views.md)
