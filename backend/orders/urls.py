from django.urls import path

from .views import (
    CheckoutView,
    MockPaymentView,
    OrderDetailView,
    OrderListView,
    OrderStatusUpdateView,
)
from .analytics import SalesChartView, OrderSummaryView

urlpatterns = [
    path("", OrderListView.as_view(), name="order-list"),
    path("checkout/", CheckoutView.as_view(), name="order-checkout"),
    path("<int:pk>/", OrderDetailView.as_view(), name="order-detail"),
    path("<int:pk>/status/", OrderStatusUpdateView.as_view(), name="order-status"),
    path("<int:pk>/pay/", MockPaymentView.as_view(), name="order-pay"),
    # Analytics
    path("analytics/sales/", SalesChartView.as_view(), name="order-sales-chart"),
    path("analytics/summary/", OrderSummaryView.as_view(), name="order-summary"),
]
