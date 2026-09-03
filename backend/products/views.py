from rest_framework import filters, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from activity.utils import log_action

from .models import Category, Product
from .serializers import CategorySerializer, ProductListSerializer, ProductSerializer


class IsAdminOrReadOnly(permissions.BasePermission):
    """Allow read to anyone; write only to admin/staff."""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_staff


class CategoryViewSet(viewsets.ModelViewSet):
    """
    /api/products/categories/
    List and manage categories.  Write ops require admin.
    """
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    lookup_field = "slug"

    def perform_create(self, serializer):
        obj = serializer.save()
        log_action(self.request.user, "category_add", f"Added Category: {obj.name}")

    def perform_update(self, serializer):
        obj = serializer.save()
        log_action(self.request.user, "category_edit", f"Edited Category: {obj.name}")

    def perform_destroy(self, instance):
        log_action(self.request.user, "category_delete", f"Deleted Category: {instance.name}")
        instance.delete()


class ProductViewSet(viewsets.ModelViewSet):
    """
    /api/products/
    Full CRUD for products. GET is public; write ops require admin.

    Query params:
      ?category=<slug>     filter by category slug
      ?min_price=<n>       price >= n
      ?max_price=<n>       price <= n
      ?condition=<value>   filter by condition
      ?size=<value>        filter by size (case-insensitive)
      ?search=<term>       search name, description, brand, color
      ?featured=true       featured products only
      ?ordering=price      sort (prefix - for descending)
      ?page_size=<n>       override page size (admin use)
    """
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "description", "brand", "color"]
    ordering_fields = ["price", "created_at", "name", "stock"]
    ordering = ["-created_at"]

    def get_queryset(self):
        # Admins can see inactive products too
        if self.request.user and self.request.user.is_staff:
            qs = Product.objects.select_related("category").all()
        else:
            qs = Product.objects.filter(is_active=True).select_related("category")

        category_slug = self.request.query_params.get("category")
        if category_slug:
            qs = qs.filter(category__slug=category_slug)

        min_price = self.request.query_params.get("min_price")
        if min_price:
            qs = qs.filter(price__gte=min_price)

        max_price = self.request.query_params.get("max_price")
        if max_price:
            qs = qs.filter(price__lte=max_price)

        condition = self.request.query_params.get("condition")
        if condition:
            qs = qs.filter(condition=condition)

        size = self.request.query_params.get("size")
        if size:
            qs = qs.filter(size__iexact=size)

        featured = self.request.query_params.get("featured")
        if featured and featured.lower() == "true":
            qs = qs.filter(is_featured=True)

        return qs

    def get_serializer_class(self):
        if self.action == "list":
            return ProductListSerializer
        return ProductSerializer

    def perform_create(self, serializer):
        obj = serializer.save()
        log_action(self.request.user, "product_add", f"Added Product: {obj.name}")

    def perform_update(self, serializer):
        obj = serializer.save()
        log_action(self.request.user, "product_edit", f"Edited Product: {obj.name}")

    def perform_destroy(self, instance):
        log_action(self.request.user, "product_delete", f"Deleted Product: {instance.name}")
        instance.delete()

    @action(detail=False, methods=["get"], url_path="featured")
    def featured(self, request):
        """GET /api/products/featured/ — quick alias for featured products."""
        qs = Product.objects.filter(is_active=True, is_featured=True).select_related("category")[:8]
        serializer = ProductListSerializer(qs, many=True, context={"request": request})
        return Response(serializer.data)

    @action(detail=False, methods=["post"], url_path="bulk-action",
            permission_classes=[permissions.IsAdminUser])
    def bulk_action(self, request):
        """
        POST /api/products/bulk-action/
        Body: { "ids": [1,2,3], "action": "delete" | "activate" | "deactivate" }
        """
        ids = request.data.get("ids", [])
        act = request.data.get("action", "")

        if not ids or act not in ("delete", "activate", "deactivate"):
            return Response(
                {"error": "Provide ids[] and action (delete|activate|deactivate)."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        qs = Product.objects.filter(id__in=ids)
        count = qs.count()

        if act == "delete":
            for p in qs:
                log_action(request.user, "product_delete", f"Bulk deleted Product: {p.name}")
            qs.delete()
            msg = f"Deleted {count} product(s)."
        elif act == "activate":
            qs.update(is_active=True)
            log_action(request.user, "product_edit", f"Bulk activated {count} product(s).")
            msg = f"Activated {count} product(s)."
        else:
            qs.update(is_active=False)
            log_action(request.user, "product_edit", f"Bulk deactivated {count} product(s).")
            msg = f"Deactivated {count} product(s)."

        return Response({"message": msg, "affected": count})
