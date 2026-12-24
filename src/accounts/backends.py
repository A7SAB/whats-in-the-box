from django.contrib.auth.backends import BaseBackend
from django.contrib.auth.hashers import make_password

from .models import User


def find_user(identifier):
    identifier = (identifier or "").strip()
    if not identifier:
        return None
    # Usernames cannot contain "@", so the two can never be confused.
    field = "email__iexact" if "@" in identifier else "username__iexact"
    return User.objects.select_related("role").filter(**{field: identifier}).first()


class UsernameOrEmailBackend(BaseBackend):
    def authenticate(self, request, username=None, password=None):
        user = find_user(username)
        if user is None:
            make_password(password)  # same work as a real check, so timing reveals nothing
            return None
        if user.check_password(password) and user.is_active:
            return user
        return None

    def get_user(self, user_id):
        # Runs on every request, so deactivating someone ends their session at once.
        return User.objects.select_related("role").filter(pk=user_id, is_active=True).first()
