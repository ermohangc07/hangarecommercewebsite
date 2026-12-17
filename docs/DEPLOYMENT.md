# Deployment

Hangar is a standard Django project, so it runs on any host that runs WSGI apps (Vercel, Render, Railway, Fly.io, a VPS with Gunicorn and Nginx, and so on). The live demo runs on Vercel.

## Vercel

Vercel detects Django from `manage.py`, serves `Hangar/wsgi.py` as one Python function and runs `collectstatic` during the build, serving `static/` from its CDN. The repository is set up for it:

| File | What it does |
| --- | --- |
| `vercel.json` | Function timeout, and leaves `frontend/`, `docs/` and tests out of the bundle |
| `.python-version` | Python 3.13 |
| `Hangar/settings.py` | When `VERCEL` is set: allows `*.vercel.app`, reads `DATABASE_URL`, points media at the committed demo photos |
| `Hangar/demo.py` | Runs `migrate` and `seed_demo` (only if the catalog is empty) when an instance starts |
| `static/demo-media/` | The 12 demo product photos, so nothing has to be written at runtime |

### First deploy

1. On [vercel.com/new](https://vercel.com/new), import the GitHub repository. Leave the framework preset and build settings as detected.
2. Under **Environment Variables**, add `SECRET_KEY` with a long random value (see the command in the checklist below). Nothing else is required. Pick all environments (Production, Preview, Development). The build works without the key, but every page returns an error until it is set, and a change only applies after a redeploy.
3. Deploy. Every push to `master` then deploys to production, and every pull request gets a preview URL.

### Database: throwaway SQLite or Postgres

Vercel's filesystem is read-only apart from `/tmp`, and each server instance has its own `/tmp`.

- **No `DATABASE_URL` (default).** Each instance creates a fresh SQLite file in `/tmp` and seeds it. Sessions are stored in signed cookies so the bag and sign-in work across instances. Accounts and orders live only until that instance is recycled, so the demo cleans itself up, but a new account can disappear between visits.
- **Postgres (recommended for a demo people sign up on).** In the Vercel project, open **Storage**, create a free **Neon** Postgres database and connect it to the project. Vercel adds `DATABASE_URL`; redeploy and the first request migrates and seeds it. Data then persists.

### Limits

- Avatar uploads are turned off while `DEMO_MODE` is on (the default on Vercel). Real uploads need object storage such as Vercel Blob through `django-storages`.
- Keep `DEBUG=False` on Vercel.

## Other hosts: checklist

1. **Environment**
   ```
   DEBUG=False
   SECRET_KEY=<long random value>
   ALLOWED_HOSTS=shop.example.com
   CSRF_TRUSTED_ORIGINS=https://shop.example.com
   ```
   Generate a key with `python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"`.
   The app refuses to start with `DEBUG=False` and the development key.

2. **Install and migrate**
   ```bash
   pip install -r requirements.txt gunicorn
   python manage.py migrate
   python manage.py collectstatic --noinput
   ```

3. **Run**
   ```bash
   gunicorn Hangar.wsgi --bind 0.0.0.0:8000
   ```

4. **Static and media files**
   - `collectstatic` copies everything into `staticfiles/`. Serve it from your web server or add [WhiteNoise](https://whitenoise.readthedocs.io/).
   - Uploaded files live in `media/`. Django does not serve them when `DEBUG=False`; configure your web server (or object storage such as S3) to serve `MEDIA_URL`.

5. **HTTPS**
   With `DEBUG=False` the settings turn on `SECURE_SSL_REDIRECT`, secure cookies, `X_FRAME_OPTIONS=DENY` and trust `X-Forwarded-Proto` from your proxy. If your platform terminates TLS and already redirects, you can set `SECURE_SSL_REDIRECT=False`.

6. **Database**
   SQLite is fine for a small shop on a single server with a persistent disk. For anything bigger, switch `DATABASES` to PostgreSQL.

7. **Check**
   ```bash
   python manage.py check --deploy
   ```

## Cache busting

Built assets have fixed names (`app.css`, `app.js`). Behind a CDN or long browser caching, bump the cache or use a hashed storage backend so visitors get new versions after a deploy.
