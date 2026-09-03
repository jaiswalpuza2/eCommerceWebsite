from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from activity.utils import log_action
from cart.models import Cart, CartItem

from .models import Order, OrderItem
from .serializers import (
    CheckoutSerializer,
    MockPaymentSerializer,
    OrderSerializer,
    OrderStatusUpdateSerializer,
)

SHIPPING_COSTS = {
    "standard": 150,
    "express": 300,
}


class CheckoutView(APIView):
    """
    POST /api/orders/checkout/
    Converts the authenticated user's cart into a new Order.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            cart = Cart.objects.prefetch_related("items__product").get(user=request.user)
        except Cart.DoesNotExist:
            return Response({"error": "Your cart is empty."}, status=status.HTTP_400_BAD_REQUEST)

        cart_items = cart.items.all()
        if not cart_items.exists():
            return Response({"error": "Your cart is empty."}, status=status.HTTP_400_BAD_REQUEST)

        errors = []
        for item in cart_items:
            if item.product.stock < item.quantity:
                errors.append(f"'{item.product.name}' only has {item.product.stock} in stock.")
        if errors:
            return Response({"errors": errors}, status=status.HTTP_400_BAD_REQUEST)

        shipping_cost = SHIPPING_COSTS.get(data["shipping_method"], 150)
        subtotal = float(cart.total)
        total = subtotal + shipping_cost

        order = Order.objects.create(
            user=request.user,
            first_name=data["first_name"],
            last_name=data["last_name"],
            phone=data["phone"],
            address=data["address"],
            city=data["city"],
            shipping_method=data["shipping_method"],
            payment_method=data["payment_method"],
            notes=data.get("notes", ""),
            subtotal=subtotal,
            shipping_cost=shipping_cost,
            total=total,
            status="pending",
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                product_name=item.product.name,
                product_image=item.product.display_image,
                price=item.product.price,
                size=item.product.size,
                quantity=item.quantity,
            )
            item.product.stock -= item.quantity
            item.product.save(update_fields=["stock"])

        cart_items.delete()

        return Response(
            {"message": "Order placed successfully!", "order": OrderSerializer(order).data},
            status=status.HTTP_201_CREATED,
        )


class OrderListView(generics.ListAPIView):
    """
    GET /api/orders/
    Returns the authenticated user's order history.
    Admins see all orders, with optional filters:
      ?status=pending|paid|shipped|delivered|cancelled
      ?date_from=YYYY-MM-DD
      ?date_to=YYYY-MM-DD
    """
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            qs = Order.objects.prefetch_related("items").all()
        else:
            qs = Order.objects.prefetch_related("items").filter(user=user)

        # Admin filters
        if user.is_staff:
            status_filter = self.request.query_params.get("status")
            if status_filter:
                qs = qs.filter(status=status_filter)

            date_from = self.request.query_params.get("date_from")
            if date_from:
                qs = qs.filter(created_at__date__gte=date_from)

            date_to = self.request.query_params.get("date_to")
            if date_to:
                qs = qs.filter(created_at__date__lte=date_to)

            search = self.request.query_params.get("search")
            if search:
                qs = qs.filter(
                    first_name__icontains=search
                ) | qs.filter(last_name__icontains=search) | qs.filter(phone__icontains=search)

        return qs


class OrderDetailView(generics.RetrieveAPIView):
    """GET /api/orders/<id>/"""
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Order.objects.prefetch_related("items").all()
        return Order.objects.prefetch_related("items").filter(user=user)


class OrderStatusUpdateView(generics.UpdateAPIView):
    """PATCH /api/orders/<id>/status/ — admin only."""
    serializer_class = OrderStatusUpdateSerializer
    permission_classes = [permissions.IsAdminUser]
    queryset = Order.objects.all()
    http_method_names = ["patch"]

    def perform_update(self, serializer):
        order = serializer.save()
        log_action(
            self.request.user,
            "order_status",
            f"Order #{order.id} status changed to '{order.status}' "
            f"for {order.first_name} {order.last_name}",
        )


class MockPaymentView(APIView):
    """POST /api/orders/<id>/pay/ — mock payment confirmation."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        try:
            order = Order.objects.get(pk=pk, user=request.user)
        except Order.DoesNotExist:
            return Response({"error": "Order not found."}, status=status.HTTP_404_NOT_FOUND)

        if order.status != "pending":
            return Response(
                {"error": f"Order is already '{order.status}'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = MockPaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        order.status = "paid"
        order.paid_at = timezone.now()
        order.payment_method = serializer.validated_data.get("payment_method", order.payment_method)
        order.save(update_fields=["status", "paid_at", "payment_method"])

        return Response({
            "message": "Payment successful. Your order is confirmed!",
            "order_id": order.id,
            "status": order.status,
            "paid_at": order.paid_at,
            "transaction_id": serializer.validated_data.get("transaction_id", "MOCK-TXN-OK"),
        })
