import shutil
import tempfile
from pathlib import Path

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from Hangar.demo import prepare_database
from shop.models import Orders, Product


class DemoTests(TestCase):
    def setUp(self):
        self.media = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.media, ignore_errors=True)

    def test_seed_reuses_photos_that_already_exist(self):
        images = Path(self.media) / "shop" / "images"
        images.mkdir(parents=True)
        (images / "everyday-tee.jpg").write_bytes(b"existing")
        with override_settings(MEDIA_ROOT=self.media):
            call_command("seed_demo", verbosity=0)
        tee = Product.objects.get(product_name="Everyday Tee")
        self.assertEqual(tee.image.name, "shop/images/everyday-tee.jpg")
        self.assertEqual((images / "everyday-tee.jpg").read_bytes(), b"existing")
        # Products without a photo on disk still get a generated one.
        self.assertTrue((images / "trail-runner.jpg").exists())

    def test_prepare_database_seeds_once(self):
        with override_settings(MEDIA_ROOT=self.media):
            prepare_database()
            count = Product.objects.count()
            prepare_database()
        self.assertEqual(count, 12)
        self.assertEqual(Product.objects.count(), 12)
        self.assertEqual(Orders.objects.count(), 1)

    def test_committed_demo_photos_cover_the_catalog(self):
        from shop.management.commands.seed_demo import CATALOG

        folder = Path(__file__).resolve().parents[2] / "static" / "demo-media" / "shop" / "images"
        for name, *_ in CATALOG:
            self.assertTrue((folder / f"{name.lower().replace(' ', '-')}.jpg").exists(), name)

    @override_settings(DEMO_MODE=True)
    def test_demo_banner(self):
        self.assertContains(self.client.get(reverse("home")), "Live demo")

    def test_no_demo_banner_by_default(self):
        self.assertNotContains(self.client.get(reverse("home")), "Live demo")
