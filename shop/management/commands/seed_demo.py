"""Load a small demo catalog so the store looks alive on a fresh install.

    python manage.py seed_demo           # add demo products (skips existing names)
    python manage.py seed_demo --reset   # delete all products first

Product photos are generated on the fly with Pillow (soft studio-style
renders), so the repository doesn't ship any third-party images.
"""
import io
import json
from datetime import date, timedelta

from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw, ImageFilter

from shop.models import OrderUpdate, Orders, Product

# name, category, sub_category, price, description, shape, background, object colour
CATALOG = [
    ("Everyday Tee", "Apparel", "Essentials", 1490,
     "Heavyweight 220 gsm organic cotton with a relaxed fit and a neckline that keeps its shape wash after wash.",
     "tee", (236, 233, 228), (250, 250, 249)),
    ("Merino Crew Sweater", "Apparel", "Knitwear", 5900,
     "Fine-gauge merino wool that regulates temperature and resists odour. Soft enough to wear next to skin.",
     "tee", (222, 226, 234), (71, 85, 105)),
    ("Overshirt Jacket", "Apparel", "Outerwear", 7400,
     "A sturdy cotton twill overshirt with two chest pockets, corozo buttons and a boxy, layer-friendly cut.",
     "tee", (232, 226, 214), (120, 98, 72)),
    ("Court Sneaker", "Footwear", "Sneakers", 8900,
     "Full-grain leather upper, cushioned insole and a stitched rubber cupsole built to last for years.",
     "shoe", (238, 238, 240), (250, 250, 250)),
    ("Trail Runner", "Footwear", "Running", 11500,
     "Lightweight mesh, a grippy lugged outsole and responsive foam for long days on and off the trail.",
     "shoe", (226, 232, 240), (59, 130, 246)),
    ("Suede Chelsea Boot", "Footwear", "Boots", 12900,
     "Water-resistant suede, elastic side panels and a Goodyear-welted sole you can resole.",
     "boot", (236, 228, 220), (146, 110, 80)),
    ("Canvas Tote", "Accessories", "Bags", 2200,
     "Thick 16 oz canvas with reinforced handles and an inside pocket for keys and cards.",
     "bag", (240, 236, 226), (214, 200, 170)),
    ("Leather Card Holder", "Accessories", "Small goods", 2900,
     "Vegetable-tanned leather that darkens beautifully with use. Holds up to six cards.",
     "card", (232, 228, 236), (40, 40, 46)),
    ("Field Watch", "Accessories", "Watches", 15900,
     "A 38 mm steel case, sapphire crystal and a clean, legible dial on a nylon strap.",
     "watch", (228, 232, 230), (30, 41, 59)),
    ("Ceramic Mug", "Home", "Kitchen", 1200,
     "Hand-glazed stoneware, 350 ml, with a comfortable handle. Dishwasher and microwave safe.",
     "mug", (238, 234, 230), (250, 248, 245)),
    ("Linen Throw", "Home", "Textiles", 4800,
     "Stone-washed European linen that gets softer every time you wash it.",
     "card", (232, 230, 224), (196, 180, 160)),
    ("Scented Candle", "Home", "Fragrance", 1900,
     "Soy wax with notes of cedar and fig. Around 45 hours of slow, clean burn.",
     "mug", (230, 228, 238), (99, 102, 241)),
]

SIZE = 1000


def _shade(color, amount):
    return tuple(max(0, min(255, int(c + amount))) for c in color)


def render(shape, bg, fg):
    """Draw a soft, minimal product render."""
    img = Image.new("RGB", (SIZE, SIZE), bg)
    # Subtle radial light.
    light = Image.new("L", (SIZE, SIZE), 0)
    ImageDraw.Draw(light).ellipse((150, 60, 850, 760), fill=90)
    light = light.filter(ImageFilter.GaussianBlur(140))
    img = Image.composite(Image.new("RGB", (SIZE, SIZE), _shade(bg, 14)), img, light)

    layer = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    dark = _shade(fg, -30)
    if shape == "tee":
        body = [(300, 330), (380, 280), (440, 300), (560, 300), (620, 280), (700, 330),
                (780, 420), (720, 470), (680, 440), (680, 740), (320, 740), (320, 440), (280, 470), (220, 420)]
        d.polygon(body, fill=fg)
        d.arc((440, 260, 560, 350), 0, 180, fill=dark, width=10)
        shadow_box = (300, 730, 700, 790)
    elif shape in ("shoe", "boot"):
        top = 330 if shape == "boot" else 470
        d.rounded_rectangle((250, 560, 790, 680), radius=60, fill=_shade(fg, 25))
        d.polygon([(260, 600), (280, top + 40), (430, top), (560, 500), (760, 560), (790, 620), (260, 640)], fill=fg)
        d.rounded_rectangle((240, 650, 800, 700), radius=24, fill=(245, 245, 245))
        for i in range(4):
            d.line([(440 + i * 34, 505 + i * 6), (470 + i * 34, 540 + i * 6)], fill=dark, width=8)
        shadow_box = (260, 690, 800, 740)
    elif shape == "bag":
        d.arc((390, 230, 610, 480), 180, 360, fill=dark, width=22)
        d.rounded_rectangle((290, 360, 710, 760), radius=28, fill=fg)
        d.rounded_rectangle((420, 460, 580, 560), radius=10, outline=dark, width=6)
        shadow_box = (300, 750, 700, 800)
    elif shape == "watch":
        d.rounded_rectangle((440, 180, 560, 820), radius=40, fill=_shade(fg, 30))
        d.ellipse((350, 350, 650, 650), fill=(210, 210, 214))
        d.ellipse((370, 370, 630, 630), fill=fg)
        d.line([(500, 500), (500, 400)], fill=(240, 240, 240), width=10)
        d.line([(500, 500), (570, 540)], fill=(240, 240, 240), width=8)
        shadow_box = (360, 800, 640, 850)
    elif shape == "mug":
        d.rounded_rectangle((330, 360, 630, 720), radius=36, fill=fg)
        d.ellipse((580, 440, 720, 620), outline=fg, width=34)
        d.ellipse((340, 340, 620, 400), fill=_shade(fg, -18))
        shadow_box = (320, 705, 700, 760)
    else:  # card / folded textile
        d.rounded_rectangle((300, 380, 700, 640), radius=26, fill=fg)
        d.rounded_rectangle((300, 380, 700, 450), radius=26, fill=_shade(fg, 18))
        shadow_box = (300, 630, 700, 690)

    shadow = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse(shadow_box, fill=(0, 0, 0, 70))
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    img = img.convert("RGBA")
    img.alpha_composite(shadow)
    # Soft inner shading on the object.
    obj_shadow = layer.filter(ImageFilter.GaussianBlur(2))
    img.alpha_composite(obj_shadow)

    # Tiny grain so it doesn't look flat.
    noise = Image.effect_noise((SIZE, SIZE), 6).convert("RGBA")
    noise.putalpha(10)
    img.alpha_composite(noise)
    buf = io.BytesIO()
    img.convert("RGB").save(buf, "JPEG", quality=86, optimize=True, progressive=True)
    return buf.getvalue()


class Command(BaseCommand):
    help = "Create a demo product catalog (with generated images) and a sample order."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete all products before seeding.")

    def handle(self, *args, reset=False, **options):
        if reset:
            deleted, _ = Product.objects.all().delete()
            self.stdout.write(f"Deleted {deleted} existing products.")

        created = 0
        today = date.today()
        for i, (name, cat, sub, price, desc, shape, bg, fg) in enumerate(CATALOG):
            if Product.objects.filter(product_name=name).exists():
                continue
            product = Product(
                product_name=name, category=cat, sub_category=sub, price=price,
                description=desc, publish_date=today - timedelta(days=i * 3),
            )
            slug = name.lower().replace(" ", "-")
            existing = f"{Product.image.field.upload_to}/{slug}.jpg"
            if default_storage.exists(existing):
                # Reuse a photo that's already there (on Vercel they ship in
                # static/demo-media/, and the disk is read-only).
                product.image.name = existing
            else:
                product.image.save(f"{slug}.jpg", ContentFile(render(shape, bg, fg)), save=False)
            product.save()
            created += 1

        if not Orders.objects.exists() and Product.objects.exists():
            first = Product.objects.order_by("pk").first()
            order = Orders.objects.create(
                items_json=json.dumps([{
                    "id": first.pk, "name": first.product_name, "quantity": 1,
                    "price": first.price, "line_total": first.price,
                }]),
                amount=first.price + 150, name="Demo Customer", email="demo@example.com",
                address="Durbar Marg 1", city="Kathmandu", state="Bagmati", zip_code="44600",
                phone="9800000000",
            )
            for text in ("The order has been placed", "Packed and ready to ship", "Out for delivery"):
                OrderUpdate.objects.create(order_id=order.order_id, update_desc=text)
            self.stdout.write(f"Created demo order #{order.order_id} (email: demo@example.com).")

        self.stdout.write(self.style.SUCCESS(f"Created {created} demo products."))
