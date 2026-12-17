# Deployment

Hangar is a standard Django project, so it runs on any host that runs WSGI apps (Render, Railway, Fly.io, a VPS with Gunicorn and Nginx, and so on).

## Checklist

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
