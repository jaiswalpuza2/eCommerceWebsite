from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CategoryViewSet, ProductViewSet
from .analytics import LowStockView

router = DefaultRouter()
router.register(r"categories", CategoryViewSet, basename="category")
router.register(r"", ProductViewSet, basename="product")

urlpatterns = [
    path("analytics/low-stock/", LowStockView.as_view(), name="low-stock"),
    path("", include(router.urls)),
]
