"""WSGI entry point. Websocket notifications need the ASGI one (`asgi.py`)."""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_pettycash.settings")

application = get_wsgi_application()
