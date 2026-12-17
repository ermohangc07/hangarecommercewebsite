from django.contrib import admin
from django.utils.html import format_html

from .models import Contact, OrderUpdate, Orders, Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("thumb", "product_name", "category", "sub_category", "price", "publish_date")
    list_display_links = ("thumb", "product_name")
    list_filter = ("category", "publish_date")
    search_fields = ("product_name", "category", "sub_category", "description")
    list_editable = ("price",)
    date_hierarchy = "publish_date"

    @admin.display(description="")
    def thumb(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="width:40px;height:40px;object-fit:cover;border-radius:6px">',
                obj.image.url,
            )
        return ""



@admin.register(Orders)
class OrdersAdmin(admin.ModelAdmin):
    list_display = ("order_id", "name", "email", "city", "amount", "created_at")
    search_fields = ("order_id", "name", "email", "phone")
    list_filter = ("created_at", "city")
    readonly_fields = ("items_json", "amount", "created_at")


@admin.register(OrderUpdate)
class OrderUpdateAdmin(admin.ModelAdmin):
    list_display = ("order_id", "update_desc", "timestamp")
    search_fields = ("order_id", "update_desc")
    list_filter = ("timestamp",)


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone", "created_at")
    search_fields = ("name", "email", "desc")
    readonly_fields = ("created_at",)
