from django import template
from django.templatetags.static import static
from django.utils.html import format_html

register = template.Library()


@register.simple_tag
def icon(name, extra=""):
    """A Lucide icon. Always decorative: the text next to it carries the meaning."""
    return format_html('<svg class="icon {}" aria-hidden="true" focusable="false"><use href="{}#{}"></use></svg>',
                       extra, static("icons.svg"), name)


@register.simple_tag(takes_context=True)
def query(context, **changes):
    """The current address with some query parameters replaced."""
    params = context["request"].GET.copy()
    for key, value in changes.items():
        params.pop(key, None)
        if value not in (None, ""):
            params[key] = value
    encoded = params.urlencode()
    return f"?{encoded}" if encoded else "?"


@register.filter
def can(caps, code):
    return code in caps


@register.filter
def commas(value):
    return f"{value or 0:,}"


@register.filter
def filesize(value):
    size = float(value or 0)
    for unit in ("bytes", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.0f} {unit}" if unit == "bytes" else f"{size:.1f} {unit}"
        size /= 1024


@register.inclusion_tag("partials/field.html")
def field(bound, help_text=None):
    return {"field": bound, "help": help_text if help_text is not None else bound.help_text,
            "widget": type(bound.field.widget).__name__}


@register.simple_tag(takes_context=True)
def admin_pages(context):
    from core.views import ADMIN_PAGES

    return [{"url": url, "icon": icon_name, "label": label}
            for capability, url, icon_name, label in ADMIN_PAGES if capability in context["caps"]]


@register.filter
def initials(user):
    words = (user.full_name or user.username).split()
    return "".join(word[0] for word in words[:2]).upper()


@register.filter
def show(value):
    """A before or after value from the audit log, in readable form."""
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, list):
        return ", ".join(str(v) for v in value) or "none"
    text = str(value)
    return text if len(text) <= 160 else f"{text[:160]}…"


@register.filter
def spaced(value):
    return str(value).replace("_", " ")
