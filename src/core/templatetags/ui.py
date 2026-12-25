from django import template
from django.templatetags.static import static
from django.urls import reverse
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
def rules(category):
    """A category's rules, for the script on the item form."""
    return " ".join(f"{name}:{need}" for name, need in category.rules.items())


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
def concat(text, value):
    return f"{text}{value}"


@register.filter
def dashless(name):
    return name.replace("-", " ")


@register.filter
def spaced(value):
    return str(value).replace("_", " ")


@register.simple_tag
def chip(category, extra=""):
    """A category's picture, or its icon on its colour when it has none."""
    if category.image:
        version = category.image.name.rsplit("/", 1)[-1][:12]
        return format_html('<span class="chip {}"><img src="{}?v={}" alt="" loading="lazy"></span>', extra,
                           reverse("category_image", args=[category.pk]), version)
    if category.logo_id:
        return logo(category.logo_id, extra)
    return format_html('<span class="chip {} c-{}">{}</span>', extra, category.colour, icon(category.icon))


@register.simple_tag
def logo(pk, extra=""):
    return format_html('<span class="chip chip-logo {}"><img src="{}" alt="" loading="lazy"></span>', extra,
                       reverse("logo", args=[pk]))


@register.simple_tag
def picture(product, extra=""):
    """The photo of a model, or else the picture of its category."""
    if not product.image:
        return chip(product.category, extra)
    version = product.image.name.rsplit("/", 1)[-1][:12]
    return format_html('<span class="chip {}"><img src="{}?v={}" alt="" loading="lazy"></span>', extra,
                       reverse("model_image", args=[product.pk]), version)


@register.simple_tag
def model_places(product, limit=3):
    """Where the listed pieces of an item, or of one line of it, are, added up by place, with the fullest place first."""
    places, lent, personal = {}, 0, 0
    for item in product.shown:
        personal += item.is_personal
        lent += sum(loan.quantity for loan in item.open_loans if not loan.for_good and not item.is_personal)
        for stock in item.stock.all():
            if stock.quantity:
                places[stock.location] = places.get(stock.location, 0) + stock.quantity
    rows = sorted(places.items(), key=lambda row: (-row[1], str(row[0])))
    return {"places": rows[:limit], "count": len(rows), "more": max(0, len(rows) - limit), "lent": lent,
            "personal": personal}


@register.simple_tag(takes_context=True)
def holder_of(context, loan):
    """Who has it, or nothing for people who may not know. Every page that shows a name goes through here."""
    return loan.held_by if loan.shown_to(context["request"].actor) else ""


@register.simple_tag
def state(item):
    """One piece in a word or two."""
    if any(stock.quantity for stock in item.stock.all()):
        return format_html('<span class="state state-free">{}</span>', "Available")
    if any(not loan.for_good for loan in item.open_loans):
        return format_html('<span class="state state-used">{}</span>', "In use")
    return format_html('<span class="state">{}</span>', "Given out" if item.open_loans else "Not in stock")


@register.filter
def must_fill(category):
    """What people have to fill in besides the name, or nothing."""
    names = [category._meta.get_field("serial_numbers" if name == "serial_number" else f"need_{name}").verbose_name.lower()
             for name, need in category.rules.items() if need == "required"]
    return ", ".join(names + [f.label for f in category.fields.all() if f.required])


@register.simple_tag(takes_context=True)
def site_logo(context):
    """The site's own logo, or the standard one. The name beside it is the text alternative."""
    logo = context["site"].logo
    address = f"{reverse('logo')}?v={logo.name[-12:]}" if logo else static("logo.svg")
    return format_html('<img class="brand-mark" src="{}" alt="">', address)
