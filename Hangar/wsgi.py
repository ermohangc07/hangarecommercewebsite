"""
WSGI config for Hangar project.

It exposes the WSGI callable as a module-level variable named ``application``.
This is also the entrypoint Vercel loads (see docs/DEPLOYMENT.md).
"""

import os

from django.conf import settings
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Hangar.settings')

application = get_wsgi_application()


def _missing_secret_key(environ, start_response):
    body = (
        b"SECRET_KEY is not set.\n\n"
        b"In Vercel, open the project, then Settings > Environment Variables, add "
        b"SECRET_KEY with a long random value for Production and Preview, and redeploy.\n"
    )
    start_response("503 Service Unavailable", [
        ("Content-Type", "text/plain; charset=utf-8"),
        ("Content-Length", str(len(body))),
    ])
    return [body]


if settings.SECRET_KEY_MISSING:
    application = _missing_secret_key
elif settings.DEMO_MODE and settings.ON_VERCEL:
    from Hangar.demo import prepare_database

    prepare_database()
