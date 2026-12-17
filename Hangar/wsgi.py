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

if settings.DEMO_MODE and settings.ON_VERCEL:
    from Hangar.demo import prepare_database

    prepare_database()
