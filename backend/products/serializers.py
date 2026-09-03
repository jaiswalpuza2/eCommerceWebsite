from rest_framework import serializers

from .models import Category, Product


class CategorySerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(
        source="products.count", read_only=True
    )

    class Meta:
        model = Category
        fields = ("id", "name", "slug", "description", "image", "product_count", "created_at")
        read_only_fields = ("id", "created_at")


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    category_slug = serializers.CharField(source="category.slug", read_only=True)
    display_image = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = (
            "id",
            "name",
            "description",
            "price",
            "stock",
            "category",
            "category_name",
            "category_slug",
            "image",
            "image_url",
            "display_image",
            "condition",
            "size",
            "brand",
            "material",
            "care_instructions",
            "color",
            "style",
            "era",
            "is_active",
            "is_featured",
            "created_at",
        )
        read_only_fields = ("id", "created_at", "category_name", "category_slug", "display_image")

    def get_display_image(self, obj):
        request = self.context.get("request")
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return obj.image_url or ""


class ProductListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing — omits verbose text fields."""
    category_name = serializers.CharField(source="category.name", read_only=True)
    category_slug = serializers.CharField(source="category.slug", read_only=True)
    display_image = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = (
            "id",
            "name",
            "price",
            "category",
            "category_name",
            "category_slug",
            "display_image",
            "condition",
            "size",
            "brand",
            "color",
            "is_featured",
            "stock",
        )

    def get_display_image(self, obj):
        request = self.context.get("request")
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return obj.image_url or ""
