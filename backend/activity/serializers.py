from rest_framework import serializers
from .models import ActivityLog


class ActivityLogSerializer(serializers.ModelSerializer):
    admin_email = serializers.CharField(source="admin.email", read_only=True, default="system")

    class Meta:
        model = ActivityLog
        fields = ("id", "admin_email", "action", "description", "created_at")
        read_only_fields = ("id", "admin_email", "created_at")
