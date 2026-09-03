from rest_framework import generics, permissions
from .models import ActivityLog
from .serializers import ActivityLogSerializer


class ActivityLogListView(generics.ListAPIView):
    """GET /api/activity/  — returns the 100 most recent admin actions."""
    serializer_class = ActivityLogSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        return ActivityLog.objects.select_related("admin").all()[:100]
