from datetime import date

from rest_framework import serializers

from products.serializers import ProductListSerializer

from .models import Cart, CartItem


class CartItemSerializer(serializers.ModelSerializer):
    product_detail = ProductListSerializer(source="product", read_only=True)
    subtotal = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True
    )

    class Meta:
        model = CartItem
        fields = ("id", "product", "product_detail", "quantity", "subtotal", "added_at")
        read_only_fields = ("id", "subtotal", "added_at", "product_detail")

    def validate_quantity(self, value):
        if value < 1:
            raise serializers.ValidationError("Quantity must be at least 1.")
        return value


class CartSerializer(serializers.ModelSerializer):
    """Used for the logged-in user's own cart — no user fields needed."""
    items = CartItemSerializer(many=True, read_only=True)
    total = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    item_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Cart
        fields = ("id", "items", "total", "item_count", "updated_at")


class AdminCartSerializer(serializers.ModelSerializer):
    """
    Extended cart serializer for admin views.
    Adds user identity fields, cart age, and abandoned flag.
    """
    items = CartItemSerializer(many=True, read_only=True)
    total = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    item_count = serializers.IntegerField(read_only=True)

    # User identity — these are the fields that were missing and caused "—"
    user_id = serializers.IntegerField(source="user.id", read_only=True)
    user_email = serializers.EmailField(source="user.email", read_only=True)
    user_full_name = serializers.CharField(
        source="user.full_name", read_only=True, default=""
    )

    # Age & abandoned status
    created_at = serializers.DateTimeField(read_only=True)
    age_days = serializers.SerializerMethodField()
    is_abandoned = serializers.SerializerMethodField()

    ABANDONED_THRESHOLD_DAYS = 7

    class Meta:
        model = Cart
        fields = (
            "id",
            "user_id",
            "user_email",
            "user_full_name",
            "items",
            "total",
            "item_count",
            "created_at",
            "updated_at",
            "age_days",
            "is_abandoned",
        )

    def get_age_days(self, obj):
        """Days since the cart was last updated."""
        if not obj.updated_at:
            return 0
        delta = date.today() - obj.updated_at.date()
        return delta.days

    def get_is_abandoned(self, obj):
        return self.get_age_days(obj) >= self.ABANDONED_THRESHOLD_DAYS


class AddToCartSerializer(serializers.Serializer):
    """Validates the body of POST /api/cart/add/."""
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1, default=1)


class UpdateCartItemSerializer(serializers.Serializer):
    """Validates the body of PATCH /api/cart/items/<id>/."""
    quantity = serializers.IntegerField(min_value=1)
