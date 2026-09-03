from rest_framework import serializers

from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    subtotal = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True
    )

    class Meta:
        model = OrderItem
        fields = (
            "id", "product", "product_name", "product_image",
            "price", "size", "quantity", "subtotal",
        )
        read_only_fields = ("id", "subtotal")


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = (
            "id",
            "user",
            "first_name",
            "last_name",
            "phone",
            "address",
            "city",
            "subtotal",
            "shipping_cost",
            "total",
            "shipping_method",
            "payment_method",
            "notes",
            "status",
            "items",
            "created_at",
            "updated_at",
            "paid_at",
        )
        read_only_fields = (
            "id", "user", "subtotal", "shipping_cost", "total",
            "status", "items", "created_at", "updated_at", "paid_at",
        )


class CheckoutSerializer(serializers.Serializer):
    """
    Accepts the checkout form data and creates an order
    from the user's current cart.
    """
    first_name = serializers.CharField(max_length=100)
    last_name = serializers.CharField(max_length=100)
    phone = serializers.CharField(max_length=20)
    address = serializers.CharField()
    city = serializers.CharField(max_length=100)
    shipping_method = serializers.ChoiceField(
        choices=["standard", "express"], default="standard"
    )
    payment_method = serializers.ChoiceField(
        choices=["cash", "esewa", "khalti"], default="cash"
    )
    notes = serializers.CharField(required=False, allow_blank=True, default="")


class OrderStatusUpdateSerializer(serializers.ModelSerializer):
    """Admin-only: update just the status field."""
    class Meta:
        model = Order
        fields = ("status",)


class MockPaymentSerializer(serializers.Serializer):
    """
    Simulates a payment confirmation.
    In production, replace this with a real gateway callback handler.
    """
    payment_method = serializers.ChoiceField(
        choices=["esewa", "khalti", "cash"],
        default="cash",
    )
    transaction_id = serializers.CharField(
        required=False, allow_blank=True,
        help_text="Mock transaction reference from the gateway.",
    )
