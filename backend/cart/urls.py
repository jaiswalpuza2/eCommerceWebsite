from django.urls import path

from .views import (
    AddToCartView,
    AdminCartDetailView,
    AdminCartListView,
    CartItemView,
    CartView,
)

urlpatterns = [
    # Customer cart
    path("", CartView.as_view(), name="cart"),
    path("add/", AddToCartView.as_view(), name="cart-add"),
    path("items/<int:item_id>/", CartItemView.as_view(), name="cart-item"),
    # Admin cart management
    path("all/", AdminCartListView.as_view(), name="cart-admin-list"),
    path("admin/<int:cart_id>/", AdminCartDetailView.as_view(), name="cart-admin-detail"),
]
