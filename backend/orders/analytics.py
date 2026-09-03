"""
Analytics views for the admin dashboard.
All endpoints require IsAdminUser.
"""
from datetime import date, timedelta

from django.db.models import Sum
from django.db.models.functions import TruncDate
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Order


class SalesChartView(APIView):
    """
    GET /api/orders/analytics/sales/?days=7   (or days=30)

    Returns daily revenue totals for the requested window.
    Response shape:
        { "labels": ["2026-08-28", ...], "data": [1500.00, ...] }
    """
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        try:
            days = int(request.query_params.get("days", 7))
        except ValueError:
            days = 7

        days = max(1, min(days, 365))
        since = date.today() - timedelta(days=days - 1)

        # Aggregate revenue per day (exclude cancelled orders)
        qs = (
            Order.objects
            .filter(created_at__date__gte=since, status__in=["paid", "shipped", "delivered"])
            .annotate(day=TruncDate("created_at"))
            .values("day")
            .annotate(revenue=Sum("total"))
            .order_by("day")
        )

        revenue_map = {row["day"]: float(row["revenue"]) for row in qs}

        labels = []
        data = []
        for i in range(days):
            d = since + timedelta(days=i)
            labels.append(d.strftime("%b %d"))
            data.append(revenue_map.get(d, 0))

        return Response({"labels": labels, "data": data})


class OrderSummaryView(APIView):
    """
    GET /api/orders/analytics/summary/
    Returns counts grouped by status plus total revenue.
    """
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        from django.db.models import Count
        stats = (
            Order.objects
            .values("status")
            .annotate(count=Count("id"))
        )
        by_status = {row["status"]: row["count"] for row in stats}

        total_revenue = (
            Order.objects
            .filter(status__in=["paid", "shipped", "delivered"])
            .aggregate(total=Sum("total"))["total"] or 0
        )

        return Response({
            "by_status": by_status,
            "total_revenue": float(total_revenue),
            "total_orders": Order.objects.count(),
        })
