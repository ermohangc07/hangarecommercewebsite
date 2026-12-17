import shutil
import tempfile
from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from authy.models import Profile

MEDIA = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=MEDIA)
class AuthFlowTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def test_sign_up_creates_user_profile_and_logs_in(self):
        res = self.client.post(reverse("sign-up"), {
            "username": "asha", "email": "asha@example.com",
            "password1": "a-Strong-pass-123", "password2": "a-Strong-pass-123",
        })
        self.assertRedirects(res, reverse("home"))
        user = User.objects.get(username="asha")
        self.assertTrue(Profile.objects.filter(user=user).exists())
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)
        # Home renders for a signed-in user without an avatar image.
        self.assertContains(self.client.get(reverse("home")), "AS")

    def test_duplicate_email_rejected(self):
        User.objects.create_user("one", "same@example.com", "pw-123456789")
        self.client.post(reverse("sign-up"), {
            "username": "two", "email": "SAME@example.com",
            "password1": "a-Strong-pass-123", "password2": "a-Strong-pass-123",
        })
        self.assertFalse(User.objects.filter(username="two").exists())

    def test_sign_in_and_post_logout(self):
        User.objects.create_user("asha", "a@example.com", "a-Strong-pass-123")
        res = self.client.post(reverse("sign-in"), {"username": "asha", "password": "a-Strong-pass-123"})
        self.assertRedirects(res, reverse("home"))
        res = self.client.post(reverse("logout"))
        self.assertRedirects(res, reverse("home"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_profile_requires_login(self):
        User.objects.create_user("asha", "a@example.com", "pw-123456789")
        res = self.client.get(reverse("profile", args=["asha"]))
        self.assertEqual(res.status_code, 302)

    def test_edit_profile_without_and_with_image(self):
        user = User.objects.create_user("asha", "a@example.com", "pw-123456789")
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse("editprofile")).status_code, 200)

        res = self.client.post(reverse("editprofile"), {"first_name": "Asha", "last_name": "Rai", "bio": "Hi"})
        self.assertRedirects(res, reverse("profile", args=["asha"]))
        user.profile.refresh_from_db()
        self.assertEqual(user.profile.display_name, "Asha Rai")

        buf = BytesIO()
        Image.new("RGB", (800, 600), "red").save(buf, "JPEG")
        upload = SimpleUploadedFile("me.jpg", buf.getvalue(), content_type="image/jpeg")
        self.client.post(reverse("editprofile"), {"first_name": "Asha", "image": upload})
        user.profile.refresh_from_db()
        with Image.open(user.profile.image.path) as img:
            self.assertLessEqual(max(img.size), 300)
        self.assertContains(self.client.get(reverse("profile", args=["asha"])), user.profile.image.url)

    @override_settings(DEMO_MODE=True)
    def test_demo_mode_turns_off_avatar_upload(self):
        user = User.objects.create_user("demo", "d@example.com", "pw-123456789")
        self.client.force_login(user)
        res = self.client.get(reverse("editprofile"))
        self.assertContains(res, "Photo uploads are turned off in the live demo.")
        self.assertNotContains(res, 'type="file"')
