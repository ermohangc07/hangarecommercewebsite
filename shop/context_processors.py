from django.conf import settings

from .models import Product


def store(request):
    """Values every template can use: store name, currency and nav categories."""
    categories = (
        Product.objects.exclude(category__isnull=True)
        .exclude(category="")
        .values_list("category", flat=True)
        .distinct()
        .order_by("category")
    )
    return {
        "STORE_NAME": settings.STORE_NAME,
        "STORE_CURRENCY": settings.STORE_CURRENCY,
        "FREE_SHIPPING_THRESHOLD": settings.FREE_SHIPPING_THRESHOLD,
        "nav_categories": list(categories[:8]),
        "DEMO_MODE": settings.DEMO_MODE,
    }
