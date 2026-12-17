from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

from shop import views as shop_views

admin.site.site_header = f"{settings.STORE_NAME} admin"
admin.site.site_title = f"{settings.STORE_NAME} admin"

urlpatterns = [
    path("", shop_views.home, name="home"),
    path("shop/", include("shop.urls")),
    path("authy/", include("authy.urls")),
    path(
        "terms-and-conditions/",
        TemplateView.as_view(template_name="pages/terms.html"),
        name="terms",
    ),
    path("admin/", admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
