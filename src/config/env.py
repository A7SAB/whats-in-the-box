"""Read configuration from the environment or from protected secret files."""
import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured


def env(name, default=""):
    return os.environ.get(name, default)


def env_bool(name, default=False):
    value = os.environ.get(name)
    return default if value is None else value.strip().lower() in {"1", "true", "yes", "on"}


def secret(name):
    """Return a secret from the file named by NAME_FILE, or from NAME.

    There is deliberately no default: the application refuses to start with a
    missing secret instead of falling back to a known one.
    """
    path = os.environ.get(f"{name}_FILE")
    if path:
        try:
            value = Path(path).read_text(encoding="utf-8").strip()
        except OSError as exc:
            raise ImproperlyConfigured(f"Cannot read the secret file for {name}: {exc.strerror}") from exc
    else:
        value = os.environ.get(name, "").strip()
    if not value:
        raise ImproperlyConfigured(f"{name} is not set. Run scripts/setup.sh to generate secrets.")
    return value


def optional_secret(name):
    """Like secret(), but a missing or empty one is fine."""
    path = os.environ.get(f"{name}_FILE")
    if path and not Path(path).is_file():
        return ""
    return secret(name) if (Path(path).read_text(encoding="utf-8").strip() if path else os.environ.get(name)) else ""
