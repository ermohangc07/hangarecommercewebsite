# Development guide

## Requirements

- Python 3.12 or newer
- Node.js 20 or newer (only if you change CSS or JavaScript)

## Backend

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # sets DEBUG=True for local work
python manage.py migrate
python manage.py seed_demo        # demo catalog; add --reset to start over
python manage.py runserver
```

Product and profile images are saved under `media/` (git-ignored). With `DEBUG=True`, Django serves them.

## Frontend

Everything the browser loads is built into `static/` from `frontend/`:

| Command (in `frontend/`) | Output |
| --- | --- |
| `npm run icons` | `templates/icons/*.svg` from Lucide |
| `npm run fonts` | `static/fonts/` (Geist) |
| `npm run build:css` | `static/css/app.css` (Tailwind, minified) |
| `npm run build:js` | `static/js/app.js` and `static/js/chunks/hero.js` (esbuild, minified) |
| `npm run build` | All of the above |
| `npm run dev:css` / `npm run dev:js` | Watch mode, run each in its own terminal |

Tailwind scans `templates/`, `shop/templates/`, `authy/templates/`, the form modules and `frontend/src/js/` for class names. If you add classes somewhere else, add an `@source` line in `app.css`.

**Commit the built files.** CI rebuilds them and fails if they differ, which catches a forgotten `npm run build`.

## Tests

```bash
python manage.py test                 # everything
python manage.py test shop.tests.test_views.CheckoutTests
```

Tests live in `shop/tests/` and `authy/tests/`. New features should come with tests; checkout and pricing changes especially.

## Conventions

- Python: PEP 8, double quotes, imports sorted (stdlib, Django, local).
- Templates: extend `base.html`, use partials for repeated markup, and use `{% url %}` instead of hard-coded paths.
- JavaScript: ES modules, behaviour attached through `data-*` attributes, no inline scripts in templates.
- Never trust prices or totals from the browser; compute them with `shop.cart.price_cart`.
- Keep migrations small and named for what they do.

## Adding a product

Use the admin at `/admin/` (create a superuser first). Products need a name, price and publish date; category, sub-category, description and image are optional but make the catalog much nicer. Square images of at least 1000 × 1000 px look best.

## Adding a tracking update

In the admin, open **Order updates** and add a row with the order's id and a short description, such as "Out for delivery". It appears on the tracker timeline straight away.
