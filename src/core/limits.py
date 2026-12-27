"""How long a text may be, counted in one way everywhere.

The limits themselves are the `max_length` of the fields. This says how to count and what to tell people. Two rules:

- A line break is one character. A browser counts it as one but sends two, so a text that fitted in the page was
  refused by the server.
- A text that is too long is refused with the two numbers. It is never cut off, because nobody would notice.

`app.js` counts in the same way while people type.
"""
from django.core.exceptions import ValidationError
from django.core.validators import MaxLengthValidator
from django.db import models

MESSAGE = "Use up to %(limit_value)d characters. This is %(show_value)d."


def length(text):
    return len(text.replace("\r\n", "\n"))


def use_everywhere():
    """Django makes these validators itself, for each form field and model field with a `max_length`."""
    MaxLengthValidator.clean = staticmethod(length)
    MaxLengthValidator.message = MESSAGE


def of(model, field):
    return model._meta.get_field(field).max_length


def check(text, most):
    MaxLengthValidator(most)(text)
    return text


class LimitedTexts:
    """For a model with long texts. Django only checks their `max_length` in forms, not for an import or a command."""

    def clean_fields(self, exclude=None):
        errors = {}
        try:
            super().clean_fields(exclude=exclude)
        except ValidationError as exc:
            errors = exc.error_dict
        for field in self._meta.concrete_fields:
            if isinstance(field, models.TextField) and field.max_length and field.name not in (exclude or ()):
                try:
                    check(getattr(self, field.name), field.max_length)
                except ValidationError as exc:
                    errors.setdefault(field.name, []).append(exc)
        if errors:
            raise ValidationError(errors)
