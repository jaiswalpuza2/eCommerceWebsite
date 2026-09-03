# Sastosaman — Second-Hand Clothing Ecommerce

A full-stack ecommerce project built for college coursework.

- **Frontend**: HTML / CSS / Vanilla JavaScript (in `frontend/`)
- **Backend**: Django 4.2 + Django REST Framework + PostgreSQL (in `backend/`)
- **Auth**: JWT via `djangorestframework-simplejwt`

---

## Project Structure

```
ecommerceWebsite/
├── frontend/          ← existing HTML/CSS/JS pages
│   ├── api.js         ← thin API client (Auth, Products, Cart, Orders)
│   ├── script.js      ← page logic (replaced static data with API calls)
│   └── *.html
│
└── backend/
    ├── manage.py
    ├── requirements.txt
    ├── seed_data.py   ← populate DB with sample products
    ├── .env.example   ← copy to .env and fill in your values
    │
    ├── sastosaman/    ← Django project (settings, root urls, wsgi)
    ├── accounts/      ← custom User model, register/login/logout/profile
    ├── products/      ← Category & Product models, search, filters
    ├── cart/          ← server-side cart per user
    └── orders/        ← checkout, order history, mock payment
```

---

## 1 — Prerequisites

| Tool | Version |
|------|---------|
| Python | 3.10 or higher |
| pip | bundled with Python |
| PostgreSQL | 14+ (optional — SQLite is the automatic fallback) |

---

## 2 — Backend Setup

### 2a. Create & activate a virtual environment

```bash
cd ecommerceWebsite/backend

# Windows (PowerShell)
python -m venv venv
venv\Scripts\Activate.ps1

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

### 2b. Install dependencies

```bash
pip install -r requirements.txt
```

### 2c. Configure environment variables

```bash
# Copy the example file
copy .env.example .env        # Windows
cp  .env.example .env         # macOS/Linux
```

Open `.env` and fill in your values:

```env
SECRET_KEY=some-long-random-string-here
DEBUG=True

# --- PostgreSQL (leave DB_NAME and DB_USER empty to use SQLite instead) ---
DB_NAME=sastosaman_db
DB_USER=postgres
DB_PASSWORD=yourpassword
DB_HOST=localhost
DB_PORT=5432

# --- CORS: origins where your frontend runs ---
# VS Code Live Server default is http://127.0.0.1:5500
CORS_ALLOWED_ORIGINS=http://127.0.0.1:5500,http://localhost:5500
```

> **SQLite shortcut**: If you don't have PostgreSQL installed, just leave
> `DB_NAME` and `DB_USER` empty in `.env`. Django will automatically create
> a `db.sqlite3` file — no extra setup required.

### 2d. Create the PostgreSQL database (skip if using SQLite)

```sql
-- Run in psql
CREATE DATABASE sastosaman_db;
```

### 2e. Run migrations

```bash
python manage.py migrate
```

### 2f. Create a superuser (Django admin account)

```bash
python manage.py createsuperuser
# Enter your email, full name, and password when prompted
```

### 2g. Seed sample products

```bash
python manage.py shell < seed_data.py
```

This inserts 4 categories and 16 sample products (migrated from the original
frontend static data).

### 2h. Start the development server

```bash
python manage.py runserver
```

The API is now live at **http://127.0.0.1:8000**

---

## 3 — Frontend Setup

No build step is needed. Open the `frontend/` folder with any static file
server. The easiest option in VS Code is the **Live Server** extension:

1. Right-click `frontend/index.html` → **Open with Live Server**
2. Your browser opens at `http://127.0.0.1:5500`

The frontend calls the backend at `http://127.0.0.1:8000/api` (hardcoded in
`frontend/api.js` — change `API_BASE` there if your backend runs on a
different port).

---

## 4 — API Reference

All endpoints return JSON. Authentication uses `Authorization: Bearer <access_token>`.

### Auth — `/api/auth/`

| Method | URL | Auth | Description |
|--------|-----|------|-------------|
| POST | `/api/auth/register/` | Public | Create account. Returns tokens + user. |
| POST | `/api/auth/login/` | Public | Log in. Returns access + refresh tokens. |
| POST | `/api/auth/logout/` | Required | Blacklist refresh token. |
| POST | `/api/auth/token/refresh/` | Public | Get new access token from refresh token. |
| GET | `/api/auth/profile/` | Required | View profile. |
| PATCH | `/api/auth/profile/` | Required | Update profile (full_name, phone, address). |

### Products — `/api/products/`

| Method | URL | Auth | Description |
|--------|-----|------|-------------|
| GET | `/api/products/` | Public | List all active products. Supports query params below. |
| GET | `/api/products/<id>/` | Public | Single product detail. |
| POST | `/api/products/` | Admin | Create a product. |
| PUT/PATCH | `/api/products/<id>/` | Admin | Update a product. |
| DELETE | `/api/products/<id>/` | Admin | Delete a product. |
| GET | `/api/products/featured/` | Public | Featured products (up to 8). |
| GET | `/api/products/categories/` | Public | List all categories. |
| POST | `/api/products/categories/` | Admin | Create category. |

**Product filter query params:**

| Param | Example | Effect |
|-------|---------|--------|
| `category` | `?category=men` | Filter by category slug |
| `min_price` | `?min_price=500` | Price ≥ value |
| `max_price` | `?max_price=1500` | Price ≤ value |
| `condition` | `?condition=good` | Filter by condition |
| `size` | `?size=M` | Filter by size (case-insensitive) |
| `search` | `?search=jacket` | Search name, description, brand, color |
| `featured` | `?featured=true` | Featured items only |
| `ordering` | `?ordering=price` | Sort by price (use `-price` for descending) |
| `page` | `?page=2` | Pagination (12 items per page) |

### Cart — `/api/cart/` (login required)

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/cart/` | View current cart (items + totals). |
| DELETE | `/api/cart/` | Clear entire cart. |
| POST | `/api/cart/add/` | Add item. Body: `{"product_id": 1, "quantity": 1}` |
| PATCH | `/api/cart/items/<id>/` | Update quantity. Body: `{"quantity": 3}` |
| DELETE | `/api/cart/items/<id>/` | Remove a single item. |

### Orders — `/api/orders/` (login required)

| Method | URL | Auth | Description |
|--------|-----|------|-------------|
| POST | `/api/orders/checkout/` | User | Place order from cart. |
| GET | `/api/orders/` | User | Order history (admin sees all). |
| GET | `/api/orders/<id>/` | User | Single order detail. |
| PATCH | `/api/orders/<id>/status/` | Admin | Update order status. |
| POST | `/api/orders/<id>/pay/` | User | Mock payment — marks order as `paid`. |

**Checkout request body:**

```json
{
  "first_name": "Ram",
  "last_name": "Sharma",
  "phone": "9801234567",
  "address": "Thamel, Kathmandu",
  "city": "Kathmandu",
  "shipping_method": "standard",
  "payment_method": "cash",
  "notes": ""
}
```

**Order statuses:** `pending` → `paid` → `shipped` → `delivered` / `cancelled`

---

## 5 — Django Admin

Visit **http://127.0.0.1:8000/admin/** and log in with the superuser you
created in step 2f.

From the admin you can:
- Add / edit / delete **Categories** and **Products** (with stock management)
- View and update **Orders** (including inline order items)
- Manage **Users** (promote to staff/admin)
- Inspect **Carts**

---

## 6 — Adding Real Payment Gateways (Future Work)

The mock payment endpoint at `POST /api/orders/<id>/pay/` is a placeholder.
To integrate a real gateway:

**eSewa:**
1. Replace `MockPaymentView` with a view that forwards to eSewa's payment URL.
2. Add a `/api/orders/esewa/verify/` callback URL that calls eSewa's
   verification API and updates the order status.

**Khalti:**
1. Use Khalti's Hosted Checkout or Direct API.
2. Add a `/api/orders/khalti/verify/` callback that calls
   `https://khalti.com/api/v2/payment/verify/` with the `token` and `amount`.

The `Order` model already has `payment_method`, `status`, and `paid_at`
fields ready for this.

---

## 7 — Common Issues

**`ModuleNotFoundError: No module named 'decouple'`**
→ Make sure your virtual environment is activated before running any
  `python` or `manage.py` commands.

**`django.db.utils.OperationalError: could not connect to server`**
→ PostgreSQL is not running, or the credentials in `.env` are wrong.
  Either start PostgreSQL or leave `DB_NAME`/`DB_USER` empty to use SQLite.

**CORS error in the browser console**
→ Check that the origin shown in the error (e.g. `http://127.0.0.1:5500`)
  is listed in `CORS_ALLOWED_ORIGINS` in your `.env` file, then restart
  the Django server.

**`401 Unauthorized` when calling cart / order APIs**
→ The user is not logged in, or the access token has expired.
  The frontend automatically tries to refresh the token once; if that also
  fails it redirects to `login.html`.

**Products page shows "Could not load products"**
→ The Django server is not running. Start it with `python manage.py runserver`.

---

## 8 — Quick-start Checklist

```
[ ] cd backend
[ ] python -m venv venv && venv\Scripts\Activate.ps1
[ ] pip install -r requirements.txt
[ ] copy .env.example .env   (then edit .env)
[ ] python manage.py migrate
[ ] python manage.py createsuperuser
[ ] python manage.py shell < seed_data.py
[ ] python manage.py runserver
[ ] Open frontend/index.html with Live Server
```
