import json
from datetime import date

from django.test import TestCase
from django.urls import reverse

from shop.models import Contact, OrderUpdate, Orders, Product


def make_product(**kwargs):
    data = {"product_name": "Ceramic Mug", "category": "Home", "price": 1200, "publish_date": date.today()}
    data.update(kwargs)
    return Product.objects.create(**data)


class PageTests(TestCase):
    def test_public_pages_render(self):
        make_product()
        for name in ("home", "shop:index", "shop:about", "shop:contact", "shop:tracker", "shop:checkout", "terms"):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_product_page(self):
        p = make_product()
        res = self.client.get(p.get_absolute_url())
        self.assertContains(res, "Ceramic Mug")

    def test_unknown_product_is_404_not_500(self):
        self.assertEqual(self.client.get(reverse("shop:product", args=[999])).status_code, 404)

    def test_product_str(self):
        self.assertEqual(str(make_product()), "Ceramic Mug")


class CatalogTests(TestCase):
    def setUp(self):
        make_product(product_name="Ceramic Mug", category="Home", price=1200)
        make_product(product_name="Trail Runner", category="Footwear", price=11500)

    def test_search(self):
        res = self.client.get(reverse("shop:index"), {"q": "trail"})
        self.assertContains(res, "Trail Runner")
        self.assertNotContains(res, "Ceramic Mug")

    def test_short_search_does_not_crash(self):
        self.assertEqual(self.client.get(reverse("shop:index"), {"q": "a"}).status_code, 200)

    def test_category_filter(self):
        res = self.client.get(reverse("shop:index"), {"category": "Home"})
        self.assertContains(res, "Ceramic Mug")
        self.assertNotContains(res, "Trail Runner")

    def test_sort_by_price(self):
        res = self.client.get(reverse("shop:index"), {"sort": "price-desc"})
        names = [p.product_name for p in res.context["products"]]
        self.assertEqual(names, ["Trail Runner", "Ceramic Mug"])

    def test_legacy_search_url_redirects(self):
        res = self.client.get(reverse("shop:search"), {"search": "mug & co"})
        self.assertRedirects(res, reverse("shop:index") + "?q=mug+%26+co")


class CartApiTests(TestCase):
    def test_prices_cart(self):
        p = make_product(price=1000)
        res = self.client.get(reverse("shop:cart_api"), {"items": json.dumps({p.pk: 3})})
        data = res.json()
        self.assertEqual(data["subtotal"], 3000)
        self.assertEqual(data["lines"][0]["name"], "Ceramic Mug")


class CheckoutTests(TestCase):
    def setUp(self):
        self.product = make_product(price=2000)

    def post(self, items):
        return self.client.post(reverse("shop:checkout"), {
            "items_json": json.dumps(items), "name": "Asha Rai", "email": "asha@example.com",
            "phone": "9800000000", "address1": "Durbar Marg 1", "address2": "",
            "city": "Kathmandu", "state": "Bagmati", "zip_code": "44600",
        })

    def test_places_order_with_server_prices(self):
        # A tampered client price is ignored: only ids and quantities are read.
        res = self.post({str(self.product.pk): 2, "price": 1})
        order = Orders.objects.get()
        self.assertRedirects(res, reverse("shop:checkout_success", args=[order.order_id]))
        self.assertEqual(order.amount, 4000 + 150)
        self.assertEqual(json.loads(order.items_json)[0]["line_total"], 4000)
        self.assertTrue(OrderUpdate.objects.filter(order_id=order.order_id).exists())

    def test_empty_cart_is_rejected(self):
        res = self.post({})
        self.assertEqual(res.status_code, 200)
        self.assertFalse(Orders.objects.exists())
        self.assertContains(res, "Your bag is empty")

    def test_missing_fields_are_rejected(self):
        res = self.client.post(reverse("shop:checkout"), {"items_json": json.dumps({self.product.pk: 1})})
        self.assertEqual(res.status_code, 200)
        self.assertFalse(Orders.objects.exists())

    def test_success_page_only_for_the_buyer(self):
        self.post({self.product.pk: 1})
        order = Orders.objects.get()
        url = reverse("shop:checkout_success", args=[order.order_id])
        self.assertContains(self.client.get(url), f"#{order.order_id}")
        self.client.cookies.clear()
        self.assertEqual(self.client.get(url).status_code, 404)


class TrackerTests(TestCase):
    def setUp(self):
        self.order = Orders.objects.create(
            items_json="[]", amount=100, name="A", email="a@example.com", address="x",
            city="y", state="z", zip_code="1", phone="1",
        )
        OrderUpdate.objects.create(order_id=self.order.order_id, update_desc="Packed and ready to ship")

    def test_shows_timeline_for_matching_email(self):
        res = self.client.post(reverse("shop:tracker"), {"order_id": self.order.order_id, "email": "A@example.com"})
        self.assertContains(res, "Packed and ready to ship")

    def test_wrong_email_reveals_nothing(self):
        res = self.client.post(reverse("shop:tracker"), {"order_id": self.order.order_id, "email": "b@example.com"})
        self.assertNotContains(res, "Packed and ready to ship")
        self.assertContains(res, "couldn't find that order")


class ContactTests(TestCase):
    def test_saves_message(self):
        res = self.client.post(reverse("shop:contact"), {
            "name": "Asha", "email": "asha@example.com", "phone": "", "desc": "Hello",
        }, follow=True)
        self.assertEqual(Contact.objects.count(), 1)
        self.assertContains(res, "Thanks for reaching out")

    def test_invalid_email(self):
        self.client.post(reverse("shop:contact"), {"name": "A", "email": "nope", "desc": "Hi"})
        self.assertFalse(Contact.objects.exists())
