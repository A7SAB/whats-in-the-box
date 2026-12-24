from django.contrib.auth.password_validation import UserAttributeSimilarityValidator
from django.core.exceptions import ValidationError


class AccountSimilarityValidator(UserAttributeSimilarityValidator):
    def __init__(self):
        super().__init__(user_attributes=("username", "email", "full_name"))


class PaddedUsernameValidator:
    """Refuse passwords that are little more than the username repeated or padded."""

    def validate(self, password, user=None):
        name = getattr(user, "username", "").lower()
        if len(name) >= 3 and name in password.lower() and len(password.lower().replace(name, "")) < 8:
            raise ValidationError("The password is mostly your username. Choose something else.")

    def get_help_text(self):
        return "Your password can't be built around your username."
