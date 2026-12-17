from django.db import models
from django.urls import reverse
from django.utils import timezone


class Product(models.Model):
    product_name = models.CharField(max_length=50)
    category = models.CharField(max_length=500, default="", blank=True, null=True)
    sub_category = models.CharField(max_length=500, default="", blank=True, null=True)
    price = models.IntegerField(default=0, help_text="Price in whole currency units.")
    description = models.CharField(max_length=50000, blank=True, null=True)
    publish_date = models.DateField()
    image = models.ImageField(upload_to="shop/images", default="", blank=True)

    class Meta:
        ordering = ["-publish_date", "-id"]

    def __str__(self):
        return self.product_name

    def get_absolute_url(self):
        return reverse("shop:product", args=[self.pk])


class Contact(models.Model):
    msgid = models.AutoField(primary_key=True)
    name = models.CharField(max_length=50)
    email = models.CharField(max_length=500, default="")
    phone = models.CharField(max_length=500, default="", blank=True)
    desc = models.CharField(max_length=50000, default="")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} <{self.email}>"


class Orders(models.Model):
    order_id = models.AutoField(primary_key=True)
    items_json = models.TextField(
        help_text="Server-priced snapshot of the cart at the time of the order."
    )
    amount = models.IntegerField(default=0, help_text="Grand total including shipping.")
    name = models.CharField(max_length=90)
    email = models.CharField(max_length=111)
    address = models.CharField(max_length=111)
    city = models.CharField(max_length=111)
    phone = models.CharField(max_length=20)
    state = models.CharField(max_length=111)
    zip_code = models.CharField(max_length=111)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "order"
        verbose_name_plural = "orders"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order #{self.order_id} - {self.name}"


class OrderUpdate(models.Model):
    update_id = models.AutoField(primary_key=True)
    order_id = models.IntegerField(db_index=True)
    update_desc = models.CharField(max_length=5000)
    timestamp = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["timestamp", "update_id"]

    def __str__(self):
        text = self.update_desc
        return text if len(text) <= 40 else text[:40] + "..."
