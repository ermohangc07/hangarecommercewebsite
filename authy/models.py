from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from PIL import Image

AVATAR_MAX_SIZE = (300, 300)


class Profile(models.Model):
    user = models.OneToOneField(User, related_name="profile", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="profile_pciture", null=True, blank=True)
    first_name = models.CharField(max_length=200, null=True, blank=True)
    last_name = models.CharField(max_length=200, null=True, blank=True)
    bio = models.CharField(max_length=200, null=True, blank=True)
    location = models.CharField(max_length=200, null=True, blank=True)
    url = models.URLField(max_length=200, null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - Profile"

    @property
    def display_name(self):
        full = " ".join(p for p in (self.first_name, self.last_name) if p)
        return full or self.user.username

    @property
    def initials(self):
        parts = [p for p in (self.first_name, self.last_name) if p]
        if parts:
            return "".join(p[0] for p in parts[:2]).upper()
        return self.user.username[:2].upper()

    @property
    def avatar_url(self):
        """URL of the uploaded avatar, or ``None`` when there isn't a usable one."""
        if self.image and self.image.storage.exists(self.image.name):
            return self.image.url
        return None

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.image:
            return
        try:
            with Image.open(self.image.path) as img:
                if img.height > AVATAR_MAX_SIZE[1] or img.width > AVATAR_MAX_SIZE[0]:
                    img.thumbnail(AVATAR_MAX_SIZE)
                    img.save(self.image.path)
        except (FileNotFoundError, NotImplementedError, OSError, ValueError):
            # Remote storage or an unreadable file: keep the original upload.
            pass


@receiver(post_save, sender=User)
def ensure_profile(sender, instance, created, **kwargs):
    """Every user gets a profile, including users created before this signal."""
    Profile.objects.get_or_create(user=instance)
