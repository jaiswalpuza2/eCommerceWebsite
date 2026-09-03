"""
seed_data.py — Populate the database with initial categories and products.

Run from the backend/ directory:
    python manage.py shell < seed_data.py
  OR
    python seed_data.py   (requires DJANGO_SETTINGS_MODULE env var)
"""
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "sastosaman.settings")
django.setup()

from products.models import Category, Product

# ---------------------------------------------------------------------------
# Categories
# ---------------------------------------------------------------------------
CATEGORIES = [
    {"name": "Men's Clothing",  "slug": "men",    "description": "Pre-loved men's fashion"},
    {"name": "Women's Clothing","slug": "women",  "description": "Pre-loved women's fashion"},
    {"name": "Kids' Clothing",  "slug": "kids",   "description": "Pre-loved children's clothing"},
    {"name": "Winter Wear",     "slug": "winter", "description": "Warm second-hand winter clothing"},
]

categories = {}
for c in CATEGORIES:
    obj, created = Category.objects.get_or_create(slug=c["slug"], defaults=c)
    categories[c["slug"]] = obj
    print(f"{'Created' if created else 'Exists '} category: {obj.name}")

# ---------------------------------------------------------------------------
# Products (migrated from the original frontend static data)
# ---------------------------------------------------------------------------
PRODUCTS = [
    {
        "name": "Vintage Denim Jacket",
        "price": 1299, "stock": 3, "category_slug": "men",
        "image_url": "https://www.alexmill.com/cdn/shop/products/206-MJ003-2191_VINTAGE-WASH_18541_1600x2133_crop_center.jpg",
        "condition": "new", "size": "M", "brand": "Levi's",
        "material": "Cotton blend fabric, medium weight. Classic denim construction with metal buttons and rivets.",
        "care_instructions": "Machine wash cold with similar colors. Tumble dry low. Do not bleach.",
        "color": "Medium blue wash", "style": "Classic trucker jacket", "era": "1990s",
        "description": "A classic vintage denim jacket in excellent condition. Perfect for layering in any season.",
        "is_featured": True,
    },
    {
        "name": "Wool Sweater",
        "price": 850, "stock": 2, "category_slug": "men",
        "image_url": "https://cdn11.bigcommerce.com/s-r7ihm/images/stencil/500x659/products/1168/3864/A794-claret__59024__26971.1564072772.jpg",
        "condition": "excellent", "size": "L", "brand": "Gap",
        "material": "100% wool, heavy weight for warmth",
        "care_instructions": "Hand wash cold. Lay flat to dry. Do not bleach.",
        "color": "Navy blue", "style": "Crew neck", "era": "2010s",
        "description": "Warm and cozy wool sweater perfect for winter. Classic design with ribbed cuffs and hem.",
        "is_featured": False,
    },
    {
        "name": "Vintage Band T-Shirt",
        "price": 599, "stock": 5, "category_slug": "men",
        "image_url": "https://solidthreads.com/cdn/shop/products/mens_bruuuce_vintage_inspired_true_black_tee_shirt_with_cool_funny_retro_springsteeen_graphic.jpg",
        "condition": "good", "size": "M", "brand": "Unknown",
        "material": "100% cotton, lightweight and soft",
        "care_instructions": "Machine wash cold. Tumble dry low.",
        "color": "Black", "style": "Graphic tee", "era": "1980s",
        "description": "Authentic vintage band t-shirt with classic rock graphics. Soft, worn-in fabric.",
        "is_featured": False,
    },
    {
        "name": "Casual Button-Up Shirt",
        "price": 450, "stock": 4, "category_slug": "men",
        "image_url": "https://dimg.dillards.com/is/image/DillardsZoom/nav2/caribbean-bird-of-paradise-textured-short-sleeve-woven-shirt/00000000_zi_45054fee-a8d1-4e9c-ad09-7b621ba76c47.jpg",
        "condition": "good", "size": "S", "brand": "H&M",
        "material": "Cotton blend, lightweight",
        "care_instructions": "Machine wash cold. Iron on medium heat if needed.",
        "color": "Light blue with subtle pattern", "style": "Casual button-up", "era": "2010s",
        "description": "Versatile button-up shirt that can be dressed up or down.",
        "is_featured": False,
    },
    {
        "name": "Floral Summer Dress",
        "price": 699, "stock": 3, "category_slug": "women",
        "image_url": "https://img.tobi.com/product_images/md/1/red-adella-ditsy-floral-mini-dress.jpg",
        "condition": "like-new", "size": "S", "brand": "Zara",
        "material": "Lightweight polyester blend with floral print",
        "care_instructions": "Hand wash cold. Line dry.",
        "color": "White with multicolor floral pattern", "style": "A-line summer dress", "era": "2020s",
        "description": "Beautiful floral summer dress perfect for warm weather.",
        "is_featured": True,
    },
    {
        "name": "Girls' Cotton Saree",
        "price": 799, "stock": 2, "category_slug": "women",
        "image_url": "https://chidiyaa.com/cdn/shop/products/img_7266.jpg",
        "condition": "fair", "size": "14-16", "brand": "Biba",
        "material": "Cotton",
        "care_instructions": "Machine wash gentle.",
        "color": "Black", "style": "Traditional", "era": "2010s",
        "description": "Simple cotton saree for young girls with printed border.",
        "is_featured": False,
    },
    {
        "name": "Kids' Colorful Sweater",
        "price": 450, "stock": 6, "category_slug": "kids",
        "image_url": "https://m.media-amazon.com/images/I/81qWn+ObhwL.jpg",
        "condition": "good", "size": "XS", "brand": "Gap Kids",
        "material": "Cotton blend, medium weight",
        "care_instructions": "Machine wash cold. Tumble dry low.",
        "color": "Multicolor stripes", "style": "Pullover sweater", "era": "2010s",
        "description": "Bright and colorful kids' sweater. Soft material keeps children warm.",
        "is_featured": False,
    },
    {
        "name": "Winter Parka Jacket",
        "price": 2100, "stock": 2, "category_slug": "winter",
        "image_url": "https://m.media-amazon.com/images/I/61iBJGpSSVL.jpg",
        "condition": "new", "size": "XL", "brand": "North Face",
        "material": "Water-resistant outer shell with down filling",
        "care_instructions": "Machine wash cold on gentle cycle. Tumble dry low.",
        "color": "Olive green", "style": "Hooded parka", "era": "2020s",
        "description": "Heavy-duty winter parka that provides excellent protection against cold weather.",
        "is_featured": True,
    },
    {
        "name": "Wool Beanie Hat",
        "price": 250, "stock": 10, "category_slug": "winter",
        "image_url": "https://m.media-amazon.com/images/I/71U1-FKvfrL.jpg",
        "condition": "excellent", "size": "S", "brand": "H&M",
        "material": "Wool blend, thick knit",
        "care_instructions": "Hand wash cold. Lay flat to dry.",
        "color": "Gray", "style": "Knit beanie", "era": "2010s",
        "description": "Warm wool beanie hat perfect for winter days.",
        "is_featured": False,
    },
    {
        "name": "Women's Leather Jacket",
        "price": 1499, "stock": 2, "category_slug": "women",
        "image_url": "https://images.unsplash.com/photo-1551028719-00167b16eac5?w=600&auto=format&fit=crop&q=80",
        "condition": "like-new", "size": "L", "brand": "Mango",
        "material": "Genuine leather with polyester lining",
        "care_instructions": "Professional leather cleaning only.",
        "color": "Black", "style": "Moto jacket", "era": "2010s",
        "description": "Stylish women's leather jacket in a classic moto style. Barely worn.",
        "is_featured": True,
    },
    {
        "name": "Casual Polo Shirt",
        "price": 350, "stock": 5, "category_slug": "men",
        "image_url": "https://uspoa ssn.in/cdn/shop/files/1_ff5e8ddd-8e98-4806-bcbc-d437886891f8e_500x.jpg",
        "condition": "good", "size": "M", "brand": "Ralph Lauren",
        "material": "100% cotton pique",
        "care_instructions": "Machine wash cold. Tumble dry low.",
        "color": "Navy blue", "style": "Classic polo", "era": "2010s",
        "description": "Classic polo shirt that's perfect for casual wear.",
        "is_featured": False,
    },
    {
        "name": "Skinny Jeans",
        "price": 799, "stock": 3, "category_slug": "women",
        "image_url": "https://images.unsplash.com/photo-1541099649105-f69ad21f3246",
        "condition": "excellent", "size": "28", "brand": "Levi's",
        "material": "Denim with elastane",
        "care_instructions": "Machine wash.",
        "color": "Blue", "style": "Jeans", "era": "2010s",
        "description": "Classic blue skinny jeans with stretch for comfort.",
        "is_featured": False,
    },
    {
        "name": "Oxford Shirt",
        "price": 499, "stock": 4, "category_slug": "men",
        "image_url": "https://images.unsplash.com/photo-1620799140408-edc6dcb6d633",
        "condition": "good", "size": "M", "brand": "Uniqlo",
        "material": "100% cotton",
        "care_instructions": "Machine wash.",
        "color": "Light blue", "style": "Dress shirt", "era": "2010s",
        "description": "Classic button-down oxford shirt for work or casual wear.",
        "is_featured": False,
    },
    {
        "name": "Bomber Jacket",
        "price": 1499, "stock": 2, "category_slug": "men",
        "image_url": "https://images.unsplash.com/photo-1551028719-00167b16eac5",
        "condition": "like-new", "size": "XL", "brand": "Alpha Industries",
        "material": "Nylon",
        "care_instructions": "Spot clean.",
        "color": "Olive green", "style": "Outerwear", "era": "2020s",
        "description": "Stylish bomber jacket with ribbed cuffs and hem.",
        "is_featured": True,
    },
    {
        "name": "Princess Dress",
        "price": 599, "stock": 4, "category_slug": "kids",
        "image_url": "https://trishscully.com/cdn/shop/products/164_2ff5c32f-f647-42ca-88b8-31a6282128be.jpg",
        "condition": "excellent", "size": "4-5", "brand": "Disney",
        "material": "Polyester",
        "care_instructions": "Hand wash.",
        "color": "Pink", "style": "Dress-up", "era": "2020s",
        "description": "Sparkly princess dress for special occasions.",
        "is_featured": False,
    },
    {
        "name": "Women's Blazer",
        "price": 1250, "stock": 3, "category_slug": "women",
        "image_url": "https://m.media-amazon.com/images/I/51tVAa54o+L.jpg",
        "condition": "excellent", "size": "M", "brand": "Mango",
        "material": "Polyester blend with light stretch",
        "care_instructions": "Dry clean only.",
        "color": "Black", "style": "Fitted blazer", "era": "2010s",
        "description": "Professional women's blazer in a classic cut. Perfect for office wear.",
        "is_featured": False,
    },
]

for p in PRODUCTS:
    cat_slug = p.pop("category_slug")
    p["category"] = categories[cat_slug]
    obj, created = Product.objects.get_or_create(
        name=p["name"], category=p["category"],
        defaults=p,
    )
    print(f"{'Created' if created else 'Exists '} product: {obj.name}")

print("\n✅ Seed complete! Categories:", Category.objects.count(), "| Products:", Product.objects.count())
