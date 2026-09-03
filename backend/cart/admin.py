from django.contrib import admin

from .models import Cart, CartItem


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ("subtotal",)

    def subtotal(self, obj):
        return f"NRs {obj.subtotal}"
    subtotal.short_description = "Subtotal"


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("user", "item_count", "total", "updated_at")
    readonly_fields = ("total", "item_count")
    inlines = [CartItemInline]

    def total(self, obj):
        return f"NRs {obj.total}"

    def item_count(self, obj):
        return obj.item_count
