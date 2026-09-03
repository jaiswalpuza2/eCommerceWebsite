"""
Root URL configuration for Sastosaman.

API structure:
  /api/auth/         → accounts app (register, login, refresh, logout, profile)
  /api/products/     → products app (categories, products, search)
  /api/cart/         → cart app
  /api/orders/       → orders app (checkout, order history, payment)
  /admin/            → Django admin
"""
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("api/auth/", include("accounts.urls")),
    path("api/products/", include("products.urls")),
    path("api/cart/", include("cart.urls")),
    path("api/orders/", include("orders.urls")),
    path("api/activity/", include("activity.urls")),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
