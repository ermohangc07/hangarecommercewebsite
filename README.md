<div align="center">

# Hangar

**A minimal, modern e-commerce store built with Django.**
Server-rendered pages, a shadcn-style design system on Tailwind CSS, a three.js hero and Motion animations.

**[View the live demo →](https://hangarecommercewebsite.vercel.app)**

[![Live demo](https://img.shields.io/badge/live%20demo-vercel-000000?logo=vercel&logoColor=white)](https://hangarecommercewebsite.vercel.app)
[![CI](https://github.com/ermohangc07/hangarecommercewebsite/actions/workflows/ci.yml/badge.svg)](https://github.com/ermohangc07/hangarecommercewebsite/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12%2B-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/django-6.0-092E20?logo=django&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/tailwind-v4-38BDF8?logo=tailwindcss&logoColor=white)
![three.js](https://img.shields.io/badge/three.js-r187-000000?logo=threedotjs&logoColor=white)

<img src="docs/screenshots/home.png" alt="Hangar home page with a 3D hero" width="100%">

</div>

## Contents

- [Live demo](#live-demo)
- [Features](#features)
- [Screenshots](#screenshots)
- [Tech stack](#tech-stack)
- [Quick start](#quick-start)
- [Configuration](#configuration)
- [Project structure](#project-structure)
- [Frontend assets](#frontend-assets)
- [Testing](#testing)
- [Documentation](#documentation)
- [Roadmap](#roadmap)

## Live demo

The store runs on Vercel at **[hangarecommercewebsite.vercel.app](https://hangarecommercewebsite.vercel.app)**. Browse the catalog, add things to the bag, check out with cash on delivery and track the order. You can also create an account.

It's a demo: no order is real, avatar uploads are turned off, and the data is reset from time to time. Try the order tracker with order `#1` and `demo@example.com`.

## Features

**Shopping**
- Catalog with search, category filters, sorting and pagination
- Product pages with quantity picker, "Buy now" and related products
- Slide-over cart drawer with live totals and a free-shipping progress bar
- Checkout with validated address form and cash on delivery
- Order confirmation page and an order tracker with a step-by-step timeline

**Accounts**
- Sign up, sign in and sign out (POST-only logout, as Django 5+ requires)
- Profile page and profile editing with optional avatar upload (auto-resized)

**Design and motion**
- shadcn/ui design tokens and components (buttons, inputs, cards, badges, sheet, dropdown, toasts) as plain Django templates
- Interactive three.js hero: iridescent shapes with pointer parallax, paused when off-screen
- Motion (motion.dev) scroll reveals, staggered grids, press and hover micro-interactions
- Light and dark mode without a flash on load, Geist typeface, Lucide icons rendered on the server
- Respects `prefers-reduced-motion`, keyboard focus states, skip link and ARIA labels

**Engineering**
- Cart totals are always computed on the server, so a tampered browser cart can't change prices
- Settings from environment variables, production hardening when `DEBUG=False`
- `seed_demo` command loads a demo catalog with generated product images
- 36 automated tests and a GitHub Actions workflow
- One-click deploys to Vercel, with a self-seeding demo database

## Screenshots

| Catalog | Product |
| --- | --- |
| <img src="docs/screenshots/catalog.png" alt="Catalog"> | <img src="docs/screenshots/product.png" alt="Product page"> |
| **Cart drawer** | **Checkout** |
| <img src="docs/screenshots/cart.png" alt="Cart drawer"> | <img src="docs/screenshots/checkout.png" alt="Checkout"> |
| **Order tracking** | **Dark mode** |
| <img src="docs/screenshots/tracker.png" alt="Order tracker"> | <img src="docs/screenshots/home-dark.png" alt="Dark mode"> |

## Tech stack

| Layer | Technology |
| --- | --- |
| Backend | Django 6.0, Python 3.12+ |
| Database | SQLite (development); PostgreSQL via `DATABASE_URL` in production |
| Styling | Tailwind CSS v4 with the shadcn/ui neutral token set |
| 3D | three.js (loaded only on the home page, as a separate chunk) |
| Animation | Motion (motion.dev) |
| Icons | Lucide, inlined as SVG by a template tag |
| Images | Pillow |
| Config | python-decouple, dj-database-url |
| Hosting | Vercel (Python runtime) |
| Build | Tailwind CLI and esbuild (built files are committed, so Node isn't needed to run the site) |

## Quick start

```bash
git clone https://github.com/ermohangc07/hangarecommercewebsite.git
cd hangarecommercewebsite

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env               # Windows: copy .env.example .env
python manage.py migrate
python manage.py seed_demo         # optional: 12 demo products and a sample order
python manage.py createsuperuser   # optional: for /admin/
python manage.py runserver
```

Open http://127.0.0.1:8000. The admin lives at http://127.0.0.1:8000/admin/.

> The demo order created by `seed_demo` can be tracked at `/shop/tracker/` with order `#1` and `demo@example.com`.

## Configuration

All settings are read from environment variables or a `.env` file. See [`.env.example`](.env.example).

| Variable | Default | Purpose |
| --- | --- | --- |
| `DEBUG` | `False` | Development mode. Must be `True` locally unless `SECRET_KEY` is set. |
| `SECRET_KEY` | dev-only key | Required when `DEBUG=False`. |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated host names. |
| `CSRF_TRUSTED_ORIGINS` | empty | e.g. `https://shop.example.com` in production. |
| `DATABASE_URL` | empty | e.g. `postgres://user:pass@host/db`. Empty means SQLite. |
| `DEMO_MODE` | `True` on Vercel | Demo banner, no avatar uploads, database created and seeded on start. |
| `TIME_ZONE` | `Asia/Kathmandu` | Used for order timestamps. |
| `STORE_NAME` | `Hangar` | Shown in the header and page titles. |
| `STORE_CURRENCY` | `Rs.` | Prefix for prices. |
| `FREE_SHIPPING_THRESHOLD` | `5000` | Orders at or above this subtotal ship free. |
| `SHIPPING_FEE` | `150` | Flat fee below the threshold. |

## Project structure

```
Hangar/                  Project settings and root URLs
shop/                    Catalog, cart pricing, checkout, tracking, contact
├── cart.py              Server-side cart parsing and pricing
├── forms.py             Contact, checkout and tracker forms
├── views.py
├── templatetags/store.py  {% icon %}, |money and query-string helpers
├── management/commands/seed_demo.py
├── templates/shop/      Page templates
└── tests/
authy/                   Sign up, sign in, profiles
├── templates/authy/
└── tests/
templates/               Base layout, partials (navbar, cart sheet, product card), icons, 404/500
static/                  Built CSS/JS, fonts, favicon (committed)
frontend/                Source for static/: Tailwind CSS, JS modules, build scripts
docs/                    Architecture, design system, development and deployment guides
```

## Frontend assets

The compiled CSS and JavaScript in `static/` are committed, so you only need Node.js if you change styles or scripts.

```bash
cd frontend
npm install
npm run build        # icons + fonts + CSS + JS
```

While working on the UI, run the watchers in two terminals:

```bash
npm run dev:css
npm run dev:js
```

See [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) for details.

## Testing

```bash
python manage.py test
```

CI runs the test suite, checks for missing migrations and verifies that the committed frontend build matches a fresh one.

## Documentation

- [Architecture](docs/ARCHITECTURE.md): how requests, the cart and orders flow
- [Design system](docs/DESIGN-SYSTEM.md): tokens, components, motion and the 3D hero
- [Development](docs/DEVELOPMENT.md): local setup, frontend workflow, conventions
- [Deployment](docs/DEPLOYMENT.md): Vercel and other hosts
- [Contributing](CONTRIBUTING.md)

## Roadmap

- Online payments (Khalti / eSewa) with server-side verification
- Product variants (size, colour) and stock tracking
- Order history on the profile page
- Transactional emails for order updates
- Object storage (for example Vercel Blob) for uploads in production

The earlier Khalti button was a client-only demo with a placeholder key and no verification, so it was removed until a real integration is built.
