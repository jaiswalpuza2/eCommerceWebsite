from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product_name", "price", "size", "quantity", "subtotal_display")

    def subtotal_display(self, obj):
        return f"NRs {obj.subtotal}"
    subtotal_display.short_description = "Subtotal"


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id", "user", "status", "payment_method",
        "shipping_method", "total", "created_at",
    )
    list_filter = ("status", "payment_method", "shipping_method")
    list_editable = ("status",)
    search_fields = ("user__email", "first_name", "last_name", "phone")
    ordering = ("-created_at",)
    readonly_fields = ("subtotal", "shipping_cost", "total", "created_at", "updated_at", "paid_at")
    inlines = [OrderItemInline]

    fieldsets = (
        ("Customer", {"fields": ("user", "first_name", "last_name", "phone")}),
        ("Shipping", {"fields": ("address", "city", "shipping_method")}),
        ("Payment", {"fields": ("payment_method", "status", "paid_at")}),
        ("Totals", {"fields": ("subtotal", "shipping_cost", "total")}),
        ("Meta", {"fields": ("notes", "created_at", "updated_at")}),
    )
