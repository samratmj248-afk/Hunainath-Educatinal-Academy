"""
WSGI config for hunainath_academy project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hunainath_academy.settings')

if os.getenv('VERCEL') or not os.access(os.path.dirname(os.path.abspath(__file__)), os.W_OK):
    import logging
    import django
    from django.core.management import call_command
    django.setup()
    try:
        from core.models import SchoolProfile
        if not SchoolProfile.objects.exists():
            call_command('migrate', interactive=False)
            call_command('seed_data')
    except Exception as exc:
        logging.getLogger(__name__).error('WSGI auto-migrate/seed failed: %s', exc)
        try:
            call_command('migrate', interactive=False)
            call_command('seed_data')
        except Exception as inner_exc:
            logging.getLogger(__name__).error('WSGI retry migrate/seed failed: %s', inner_exc)

application = get_wsgi_application()
app = application
