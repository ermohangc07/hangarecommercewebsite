from functools import lru_cache
from pathlib import Path

from django import template
from django.conf import settings
from django.contrib.humanize.templatetags.humanize import intcomma
from django.utils.html import format_html
from django.utils.safestring import mark_safe

register = template.Library()

ICON_DIR = Path(settings.BASE_DIR) / "templates" / "icons"


@register.filter
def money(value):
    """Format a whole-number amount as ``Rs. 1,200``."""
    try:
        value = int(value)
    except (TypeError, ValueError):
        return value
    return f"{settings.STORE_CURRENCY} {intcomma(value)}"


@lru_cache(maxsize=None)
def _icon_svg(name):
    path = ICON_DIR / f"{name}.svg"
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8").strip()


@register.simple_tag
def icon(name, css="size-4"):
    """Inline a Lucide icon: ``{% icon "shopping-bag" "size-5" %}``.

    Icons are rendered on the server, so there's no flash while JS loads.
    Run ``npm run icons`` in ``frontend/`` to add new ones.
    """
    svg = _icon_svg(name)
    if not svg:
        return ""
    return mark_safe(svg.replace("<svg ", format_html('<svg class="{}" ', css), 1))


@register.simple_tag(takes_context=True)
def query_transform(context, **kwargs):
    """Rebuild the current query string with some keys replaced."""
    params = context["request"].GET.copy()
    for key, value in kwargs.items():
        if value in (None, ""):
            params.pop(key, None)
        else:
            params[key] = value
    return params.urlencode()
