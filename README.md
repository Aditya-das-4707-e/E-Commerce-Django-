# NOVASTORE — E-Commerce Platform

A premium e-commerce web application built with Django 6.0, featuring a unique dark navy + gold design, session-based cart, MySQL/SQLite dual-mode database, and full Docker support.

## Quick Start

```bash
# Local (SQLite)
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver

# Docker (MySQL)
docker compose up -d
# Site at http://localhost:8001
```

**Admin Panel:** `http://localhost:8000/admin/` (or port 8001)
**Credentials:** `admin` / `admin123`

---

## Features

- **User Auth** — Register, login/logout, profile management with address fields
- **Product Catalog** — Categories, product grid, detail pages, search (`?q=`), category filtering
- **Shopping Cart** — Session-based, add/remove/update quantities, persistent across sessions
- **Checkout** — Pre-filled from user profile, creates order + order items
- **Order Management** — Order confirmation, order history with color-coded status badges
- **Admin Dashboard** — Manage products (inline edit), orders (status updates), categories
- **Responsive Design** — Mobile-first, works on all screen sizes
- **Seed Data** — 68 realistic products across 6 categories with generated images

---

## Directory Structure

```
├── config/                    # Django project settings
│   ├── settings.py            # DB dual-mode, apps, middleware, templates, static
│   ├── urls.py                # Root URL routing (admin, accounts, cart, orders, products)
│   ├── wsgi.py                # Gunicorn entry point
│   └── asgi.py                # ASGI entry point
│
├── accounts/                  # User registration & profiles
│   ├── models.py              # Profile model (phone, address, city, state, pincode)
│   ├── forms.py               # RegistrationForm, LoginForm, ProfileForm
│   ├── views.py               # register, user_login, profile
│   └── urls.py                # register/, login/, logout/, profile/
│
├── products/                  # Product catalog
│   ├── models.py              # Category + Product models
│   ├── views.py               # home, product_list, product_detail
│   ├── urls.py                # /, products/, products/<slug>, product/<slug>
│   ├── admin.py               # CategoryAdmin, ProductAdmin
│   └── management/commands/
│       ├── seed_data.py       # Seeds 68 products across 6 categories
│       └── download_images.py # Generate/download product images
│
├── cart/                      # Session-based shopping cart
│   ├── cart.py                # Cart class (add, remove, update, clear, iter, len, total)
│   ├── views.py               # cart_detail, cart_add, cart_remove, cart_update
│   ├── urls.py                # /, add/<id>, remove/<id>, update/<id>
│   └── context_processors.py  # cart_total_items, cart_total_price globally
│
├── orders/                    # Order placement & history
│   ├── models.py              # Order (status workflow) + OrderItem
│   ├── forms.py               # OrderForm (shipping details)
│   ├── views.py               # checkout, order_confirmation, order_history
│   ├── urls.py                # checkout/, confirmation/<id>, history/
│   └── admin.py               # OrderAdmin with inline OrderItem
│
├── templates/                 # All HTML templates
│   ├── base.html              # Header, nav, messages, footer
│   ├── products/              # home.html, list.html, detail.html
│   ├── accounts/              # login.html, register.html, profile.html
│   ├── cart/                  # detail.html
│   └── orders/                # checkout.html, confirmation.html, history.html
│
├── static/                    # Frontend assets
│   ├── css/style.css          # Full design system (817 lines)
│   └── js/main.js             # Auto-dismiss messages
│
├── media/                     # Uploaded images (categories/, products/)
├── Dockerfile                 # Python 3.12-slim, Gunicorn, Whitenoise
├── docker-compose.yml         # MySQL 8.0 + web service
├── docker-entrypoint.sh       # Wait for DB, migrate, seed, start server
└── requirements.txt           # Django 6.0.7, gunicorn, mysqlclient, pillow, whitenoise
```

---

## Design

The UI is a custom design distinct from Amazon/Flipkart — a premium, minimalist aesthetic:

| Element | Style |
|---------|-------|
| **Primary** | Deep navy `#0f1724` |
| **Accent** | Warm gold `#c89b3c` |
| **Background** | Warm off-white `#f5f3ef` |
| **Typography** | Inter (Google Fonts), weights 400-800 |
| **Cards** | White with subtle shadow, 12px radius, hover lift effect |
| **Grid** | Auto-fill responsive product grid (min 270px) |
| **Badges** | Pill-shaped "Sale" / "New" badges |
| **Animations** | Smooth hover transitions, message slide-in |

---

## Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `DJANGO_SECRET_KEY` | `django-insecure-change-me-in-production` | Django signing key |
| `DJANGO_DEBUG` | `True` | Debug mode |
| `DJANGO_ALLOWED_HOSTS` | `*` | Comma-separated hosts |
| `DB_HOST` | _(empty)_ | Set to use MySQL, empty = SQLite |
| `DB_PORT` | `3306` | MySQL port |
| `DB_NAME` | `db.sqlite3` | Database name |
| `DB_USER` | _(empty)_ | MySQL user |
| `DB_PASSWORD` | _(empty)_ | MySQL password |

---

## Docker

### Build & Run Standalone

```bash
docker build -t aditya81888/novastore:latest .
docker run -p 8000:8000 \
  -e DJANGO_SECRET_KEY=your-secret-key \
  aditya81888/novastore:latest
```

### Docker Compose (with MySQL)

```bash
docker compose up -d
```

This starts:
- **MySQL 8.0** on port `3307` with persistent volume `mysql_data`
- **Web** on port `8001`, auto-waits for MySQL, runs migrations + seed data

### What the Entrypoint Does

1. Waits for MySQL readiness (via `nc`)
2. Runs `migrate --noinput`
3. Runs `seed_data` (68 products, 6 categories)
4. Creates admin superuser (if not exists)
5. Starts Gunicorn with 4 workers

---

## API Routes

| Path | Name | Description |
|------|------|-------------|
| `/` | `home` | Homepage with featured products & categories |
| `/products/` | `product_list` | All products (search with `?q=`) |
| `/products/<slug:category_slug>/` | `product_list_by_category` | Filtered by category |
| `/product/<slug:slug>/` | `product_detail` | Product detail page |
| `/accounts/register/` | `register` | User registration |
| `/accounts/login/` | `login` | User login |
| `/accounts/logout/` | `logout` | User logout |
| `/accounts/profile/` | `profile` | Profile management |
| `/cart/` | `cart_detail` | Shopping cart |
| `/cart/add/<int:id>/` | `cart_add` | Add to cart |
| `/cart/remove/<int:id>/` | `cart_remove` | Remove from cart |
| `/cart/update/<int:id>/` | `cart_update` | Update quantity |
| `/orders/checkout/` | `checkout` | Place order |
| `/orders/confirmation/<int:id>/` | `order_confirmation` | Order receipt |
| `/orders/history/` | `order_history` | Past orders |
| `/admin/` | — | Django admin panel |

---

## Seed Data

Run `python manage.py seed_data` to populate the database with:

- **6 Categories:** Electronics, Fashion, Home & Living, Books, Sports, Beauty
- **68 Products** with realistic Indian pricing, detailed descriptions, stock levels
- Product images generated programmatically with Pillow (colored backgrounds + shapes + text)
- First 8 products marked as `featured`

---

## Commands

```bash
python manage.py seed_data                    # Seed 68 products + 6 categories
python manage.py download_images              # Regenerate product images
python manage.py download_images --source picsum  # Try Picsum photos, fallback to generate
python manage.py createsuperuser              # Create admin user
```

---

## Tech Stack

- **Backend:** Django 6.0.7, Python 3.12
- **Database:** SQLite (dev) / MySQL 8.0 (production)
- **Server:** Gunicorn 26 with Whitenoise (static files)
- **Image Processing:** Pillow 12.3
- **Frontend:** Vanilla CSS (custom design system), Inter font, no JS framework
- **Container:** Docker, docker-compose
