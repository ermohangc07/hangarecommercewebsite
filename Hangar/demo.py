"""Create and seed the demo database when the app starts on Vercel.

Vercel has no release step for running ``migrate``, so the WSGI entrypoint calls
:func:`prepare_database` once per server instance when ``DEMO_MODE`` is on:

* Without ``DATABASE_URL`` the database is a fresh SQLite file in ``/tmp``.
  Every new instance builds its own copy, so the demo resets itself.
* With ``DATABASE_URL`` (Postgres) the data persists. Migrations and the seed
  run under an advisory lock so two instances starting together don't race,
  and the seed only fills an empty catalog.
"""
import logging

from django.core.management import call_command
from django.db import connection

logger = logging.getLogger(__name__)

# Arbitrary constant that identifies this app's lock in pg_advisory_lock.
_LOCK_ID = 7_461_826


def _migrate_and_seed():
    from shop.models import Product

    call_command("migrate", interactive=False, verbosity=0)
    if not Product.objects.exists():
        call_command("seed_demo", verbosity=0)


def prepare_database():
    try:
        if connection.vendor == "postgresql":
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_advisory_lock(%s)", [_LOCK_ID])
                try:
                    _migrate_and_seed()
                finally:
                    cursor.execute("SELECT pg_advisory_unlock(%s)", [_LOCK_ID])
        else:
            _migrate_and_seed()
    except Exception:
        # Keep serving; the error pages and logs will show what went wrong.
        logger.exception("Preparing the demo database failed")
