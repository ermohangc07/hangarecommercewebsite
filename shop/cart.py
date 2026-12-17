"""Server-side cart pricing.

The cart lives in the browser (localStorage) as ``{product_id: quantity}``.
Whenever totals matter (the cart drawer, checkout, the order record) the
server looks the products up again and computes every price itself, so a
tampered cart can never change what an order costs.
"""
import json
from dataclasses import dataclass, field

from django.conf import settings

from .models import Product

MAX_QTY_PER_LINE = 99
MAX_LINES = 50


def parse_cart(raw):
    """Turn untrusted cart data (a JSON string or dict) into ``{id: qty}``.

    Accepts the current ``{"3": 2}`` shape and the legacy ``{"pr3": [2, "Name"]}``
    shape older versions of the site stored. Anything malformed is dropped.
    """
    if isinstance(raw, (str, bytes)):
        try:
            raw = json.loads(raw or "{}")
        except (TypeError, ValueError):
            return {}
    if not isinstance(raw, dict):
        return {}

    cart = {}
    for key, value in list(raw.items())[:MAX_LINES]:
        key = str(key).removeprefix("pr")
        if isinstance(value, (list, tuple)):
            value = value[0] if value else 0
        try:
            product_id = int(key)
            qty = int(value)
        except (TypeError, ValueError):
            continue
        if product_id > 0 and qty > 0:
            cart[product_id] = min(qty, MAX_QTY_PER_LINE)
    return cart


@dataclass
class CartLine:
    product: Product
    quantity: int

    @property
    def line_total(self):
        return self.product.price * self.quantity

    def as_dict(self):
        p = self.product
        return {
            "id": p.pk,
            "name": p.product_name,
            "category": p.category or "",
            "price": p.price,
            "quantity": self.quantity,
            "line_total": self.line_total,
            "image": p.image.url if p.image else "",
            "url": p.get_absolute_url(),
        }


@dataclass
class PricedCart:
    lines: list = field(default_factory=list)

    @property
    def subtotal(self):
        return sum(line.line_total for line in self.lines)

    @property
    def item_count(self):
        return sum(line.quantity for line in self.lines)

    @property
    def shipping(self):
        if not self.lines or self.subtotal >= settings.FREE_SHIPPING_THRESHOLD:
            return 0
        return settings.SHIPPING_FEE

    @property
    def total(self):
        return self.subtotal + self.shipping

    @property
    def is_empty(self):
        return not self.lines

    def as_dict(self):
        return {
            "lines": [line.as_dict() for line in self.lines],
            "item_count": self.item_count,
            "subtotal": self.subtotal,
            "shipping": self.shipping,
            "total": self.total,
            "free_shipping_threshold": settings.FREE_SHIPPING_THRESHOLD,
            "currency": settings.STORE_CURRENCY,
        }


def price_cart(cart):
    """Price a parsed cart against the database. Unknown products are skipped."""
    products = Product.objects.in_bulk(list(cart.keys()))
    lines = [
        CartLine(product=products[pid], quantity=qty)
        for pid, qty in cart.items()
        if pid in products
    ]
    return PricedCart(lines=lines)
