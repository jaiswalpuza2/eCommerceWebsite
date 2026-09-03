from django.contrib import admin

from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "created_at")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name", "category", "price", "stock",
        "condition", "size", "is_active", "is_featured", "created_at",
    )
    list_filter = ("category", "condition", "is_active", "is_featured")
    list_editable = ("price", "stock", "is_active", "is_featured")
    search_fields = ("name", "brand", "description")
    prepopulated_fields = {}
    ordering = ("-created_at",)
    fieldsets = (
        ("Basic Info", {"fields": ("name", "description", "price", "stock", "category")}),
        ("Media", {"fields": ("image", "image_url")}),
        ("Clothing Details", {"fields": ("condition", "size", "brand", "material", "care_instructions", "color", "style", "era")}),
        ("Flags", {"fields": ("is_active", "is_featured")}),
    )
