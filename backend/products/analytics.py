"""Low-stock and stock-status analytics for the admin dashboard."""
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Product
from .serializers import ProductListSerializer


class LowStockView(APIView):
    """
    GET /api/products/analytics/low-stock/?threshold=5

    Returns products whose stock is below the given threshold (default 5).
    """
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        try:
            threshold = int(request.query_params.get("threshold", 5))
        except ValueError:
            threshold = 5

        qs = (
            Product.objects
            .filter(is_active=True, stock__lt=threshold)
            .select_related("category")
            .order_by("stock")
        )
        serializer = ProductListSerializer(qs, many=True, context={"request": request})
        return Response({
            "threshold": threshold,
            "count": qs.count(),
            "products": serializer.data,
        })
