"""
Utility function to create an ActivityLog entry from anywhere in the codebase.
Usage:
    from activity.utils import log_action
    log_action(request.user, "product_add", "Admin added Product: Vintage Denim Jacket")
"""
from .models import ActivityLog


def log_action(admin_user, action: str, description: str):
    """Silently create an ActivityLog — never raises, so it won't break views."""
    try:
        ActivityLog.objects.create(
            admin=admin_user,
            action=action,
            description=description,
        )
    except Exception:
        pass
