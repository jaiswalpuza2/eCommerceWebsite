from django.conf import settings
from django.db import models


class ActivityLog(models.Model):
    """Records every significant admin action for the activity log feed."""

    ACTION_CHOICES = [
        ("product_add",    "Product Added"),
        ("product_edit",   "Product Edited"),
        ("product_delete", "Product Deleted"),
        ("category_add",   "Category Added"),
        ("category_edit",  "Category Edited"),
        ("category_delete","Category Deleted"),
        ("order_status",   "Order Status Changed"),
        ("user_edit",      "User Edited"),
        ("user_delete",    "User Deleted"),
        ("user_toggle",    "User Activated/Deactivated"),
        ("other",          "Other"),
    ]

    admin = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="activity_logs",
    )
    action = models.CharField(max_length=30, choices=ACTION_CHOICES)
    description = models.CharField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.action}] {self.description}"
