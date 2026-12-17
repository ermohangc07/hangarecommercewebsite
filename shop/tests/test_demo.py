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


class VercelSecretKeyTests(TestCase):
    """Start the app in a subprocess, from a copy of the project, as Vercel would."""

    def setUp(self):
        root = Path(__file__).resolve().parents[2]
        self.project = Path(tempfile.mkdtemp()) / "project"
        self.addCleanup(shutil.rmtree, self.project.parent, ignore_errors=True)
        shutil.copytree(root, self.project, ignore=shutil.ignore_patterns(
            ".git", "frontend", "docs", "staticfiles", "media", "*.sqlite3", ".vercel-secret-key", "__pycache__",
        ))

    def _run(self, code, **env):
        import os
        import subprocess
        import sys

        clean = {k: v for k, v in os.environ.items() if k not in ("SECRET_KEY", "DEBUG", "CI", "VERCEL", "DATABASE_URL")}
        clean.update(env)
        setup = "import os; os.environ['DJANGO_SETTINGS_MODULE']='Hangar.settings';"
        return subprocess.run([sys.executable, "-c", setup + code], cwd=self.project, env=clean,
                              capture_output=True, text=True)

    def _key(self, **env):
        return self._run("from django.conf import settings; print(settings.SECRET_KEY_MISSING, settings.SECRET_KEY)", **env)

    def test_build_generates_a_key_that_the_runtime_reuses(self):
        build = self._key(VERCEL="1", CI="1")
        self.assertEqual(build.returncode, 0, build.stderr)
        key_file = self.project / ".vercel-secret-key"
        self.assertTrue(key_file.exists())
        runtime = self._key(VERCEL="1")
        self.assertEqual(runtime.stdout.split(), ["False", key_file.read_text().strip()])

    def test_missing_key_on_vercel_serves_a_clear_503(self):
        res = self._run(
            "from Hangar.wsgi import application;"
            "out=[]; body=b''.join(application({'REQUEST_METHOD':'GET','PATH_INFO':'/'}, lambda s,h: out.append(s)));"
            "print(out[0]); print(body.decode())",
            VERCEL="1",
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("503", res.stdout)
        self.assertIn("SECRET_KEY is not set", res.stdout)

    def test_missing_key_elsewhere_still_refuses_to_start(self):
        res = self._key()
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("SECRET_KEY must be set", res.stderr)
