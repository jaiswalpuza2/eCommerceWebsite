from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from products.models import Product

from .models import Cart, CartItem
from .serializers import (
    AddToCartSerializer,
    AdminCartSerializer,
    CartSerializer,
    UpdateCartItemSerializer,
)


def get_or_create_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


# ---------------------------------------------------------------------------
# Customer-facing cart views
# ---------------------------------------------------------------------------

class CartView(APIView):
    """
    GET  /api/cart/   — view current user's cart
    DELETE /api/cart/ — clear the current user's cart
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        cart = get_or_create_cart(request.user)
        serializer = CartSerializer(cart, context={"request": request})
        return Response(serializer.data)

    def delete(self, request):
        cart = get_or_create_cart(request.user)
        cart.items.all().delete()
        return Response({"message": "Cart cleared."}, status=status.HTTP_200_OK)


class AddToCartView(APIView):
    """POST /api/cart/add/  Body: { "product_id": int, "quantity": int }"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = AddToCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product_id = serializer.validated_data["product_id"]
        quantity = serializer.validated_data["quantity"]

        try:
            product = Product.objects.get(id=product_id, is_active=True)
        except Product.DoesNotExist:
            return Response(
                {"error": "Product not found."}, status=status.HTTP_404_NOT_FOUND
            )

        if product.stock < quantity:
            return Response(
                {"error": f"Only {product.stock} items available in stock."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cart = get_or_create_cart(request.user)
        item, created = CartItem.objects.get_or_create(cart=cart, product=product)
        if not created:
            item.quantity += quantity
        else:
            item.quantity = quantity
        item.save()

        return Response(
            CartSerializer(cart, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )


class CartItemView(APIView):
    """
    PATCH  /api/cart/items/<item_id>/ — update quantity
    DELETE /api/cart/items/<item_id>/ — remove single item
    """
    permission_classes = [permissions.IsAuthenticated]

    def _get_item(self, request, item_id):
        try:
            return CartItem.objects.select_related("cart").get(
                id=item_id, cart__user=request.user
            )
        except CartItem.DoesNotExist:
            return None

    def patch(self, request, item_id):
        item = self._get_item(request, item_id)
        if not item:
            return Response(
                {"error": "Cart item not found."}, status=status.HTTP_404_NOT_FOUND
            )
        serializer = UpdateCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item.quantity = serializer.validated_data["quantity"]
        item.save()
        return Response(CartSerializer(item.cart, context={"request": request}).data)

    def delete(self, request, item_id):
        item = self._get_item(request, item_id)
        if not item:
            return Response(
                {"error": "Cart item not found."}, status=status.HTTP_404_NOT_FOUND
            )
        cart = item.cart
        item.delete()
        return Response(CartSerializer(cart, context={"request": request}).data)


# ---------------------------------------------------------------------------
# Admin cart views
# ---------------------------------------------------------------------------

class AdminCartListView(generics.ListAPIView):
    """
    GET /api/cart/all/
    Admin only — lists all carts (with user info, age, abandoned flag).
    Only returns carts that have at least one item by default.
    Pass ?include_empty=true to include empty carts.
    """
    serializer_class = AdminCartSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        qs = (
            Cart.objects
            .prefetch_related("items__product")
            .select_related("user")
            .all()
            .order_by("-updated_at")
        )
        include_empty = self.request.query_params.get("include_empty", "false")
        if include_empty.lower() != "true":
            # Only carts that actually have items
            qs = qs.filter(items__isnull=False).distinct()
        return qs


class AdminCartDetailView(APIView):
    """
    GET    /api/cart/admin/<cart_id>/ — full cart detail for admin
    DELETE /api/cart/admin/<cart_id>/ — clear all items (empties the cart)
    """
    permission_classes = [permissions.IsAdminUser]

    def _get_cart(self, cart_id):
        try:
            return (
                Cart.objects
                .prefetch_related("items__product")
                .select_related("user")
                .get(id=cart_id)
            )
        except Cart.DoesNotExist:
            return None

    def get(self, request, cart_id):
        cart = self._get_cart(cart_id)
        if not cart:
            return Response(
                {"error": "Cart not found."}, status=status.HTTP_404_NOT_FOUND
            )
        return Response(AdminCartSerializer(cart, context={"request": request}).data)

    def delete(self, request, cart_id):
        cart = self._get_cart(cart_id)
        if not cart:
            return Response(
                {"error": "Cart not found."}, status=status.HTTP_404_NOT_FOUND
            )
        count = cart.items.count()
        cart.items.all().delete()
        return Response(
            {"message": f"Cart cleared. {count} item(s) removed."},
            status=status.HTTP_200_OK,
        )
