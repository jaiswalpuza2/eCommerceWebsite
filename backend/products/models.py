from django.db import models


class Category(models.Model):
    """Top-level product category (men, women, kids, winter, …)."""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="categories/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Product(models.Model):
    """A single second-hand clothing item."""

    CONDITION_CHOICES = [
        ("new", "New"),
        ("like-new", "Like New"),
        ("excellent", "Excellent"),
        ("good", "Good"),
        ("fair", "Fair"),
    ]

    # Core fields matching the existing frontend data shape
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=1)
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, related_name="products"
    )
    image = models.ImageField(upload_to="products/", blank=True, null=True)
    image_url = models.URLField(max_length=500, blank=True)   # for seeded external URLs

    # Clothing-specific fields
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default="good")
    size = models.CharField(max_length=20, blank=True)
    brand = models.CharField(max_length=100, blank=True)
    material = models.TextField(blank=True)
    care_instructions = models.TextField(blank=True)
    color = models.CharField(max_length=100, blank=True)
    style = models.CharField(max_length=100, blank=True)
    era = models.CharField(max_length=50, blank=True)

    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.size})"

    @property
    def display_image(self):
        """Return the best available image URL."""
        if self.image:
            return self.image.url
        return self.image_url or ""
