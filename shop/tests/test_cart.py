from datetime import date

from django.test import TestCase, override_settings

from shop.cart import parse_cart, price_cart
from shop.models import Product


class ParseCartTests(TestCase):
    def test_accepts_current_shape(self):
        self.assertEqual(parse_cart('{"3": 2, "5": 1}'), {3: 2, 5: 1})

    def test_accepts_legacy_shape(self):
        self.assertEqual(parse_cart('{"pr3": [2, "Mug"]}'), {3: 2})

    def test_drops_garbage(self):
        self.assertEqual(parse_cart('{"x": 1, "4": -2, "5": "abc", "6": 0}'), {})
        self.assertEqual(parse_cart("not json"), {})
        self.assertEqual(parse_cart("[1, 2]"), {})

    def test_caps_quantity(self):
        self.assertEqual(parse_cart('{"1": 5000}'), {1: 99})


@override_settings(FREE_SHIPPING_THRESHOLD=5000, SHIPPING_FEE=150)
class PriceCartTests(TestCase):
    def setUp(self):
        self.mug = Product.objects.create(product_name="Mug", price=1200, publish_date=date.today())
        self.boot = Product.objects.create(product_name="Boot", price=9000, publish_date=date.today())

    def test_prices_from_database_and_adds_shipping(self):
        priced = price_cart({self.mug.pk: 2})
        self.assertEqual(priced.subtotal, 2400)
        self.assertEqual(priced.shipping, 150)
        self.assertEqual(priced.total, 2550)

    def test_free_shipping_over_threshold(self):
        priced = price_cart({self.boot.pk: 1})
        self.assertEqual(priced.shipping, 0)
        self.assertEqual(priced.total, 9000)

    def test_unknown_products_are_ignored(self):
        priced = price_cart({999: 3})
        self.assertTrue(priced.is_empty)
        self.assertEqual(priced.total, 0)
