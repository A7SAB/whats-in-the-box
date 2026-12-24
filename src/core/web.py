"""Small helpers shared by the views."""
from functools import wraps

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator


def needs(*capabilities):
    """Allow a view only to people holding at least one of these capabilities.

    The service functions check again, so forgetting this can never open a hole.
    """
    def decorate(view):
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            request.actor.require(*capabilities)
            return view(request, *args, **kwargs)
        return wrapped
    return decorate


def apply_errors(form, exc):
    """Show a service's ValidationError on the form it came from."""
    if hasattr(exc, "error_dict"):
        for name, errors in exc.error_dict.items():
            form.add_error(name if name in form.fields else None, errors)
    else:
        form.add_error(None, exc)


def attempt(request, function, *args, success="", **kwargs):
    """Call a service from a button press and report the outcome as a message."""
    try:
        result = function(*args, **kwargs)
    except ValidationError as exc:
        messages.error(request, " ".join(exc.messages))
        return None
    if success:
        messages.success(request, success)
    return result if result is not None else True



def paginate(request, queryset, size):
    return Paginator(queryset, size).get_page(request.GET.get("page"))
