"""API de prueba para las Conexiones externas de VentanIA. Sin base de datos."""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from django.core.management.utils import get_random_secret_key

BASE_DIR = Path(__file__).resolve().parent.parent

# La llave que VentanIA manda en el header x-api-key. Sin ella la API no arranca.
API_KEY = os.environ.get("API_KEY", "").strip()
if not API_KEY:
    raise ImproperlyConfigured("Falta la variable de entorno API_KEY")

# No hay sesiones ni datos firmados: puede ser distinta en cada arranque
SECRET_KEY = os.environ.get("SECRET_KEY") or get_random_secret_key()
DEBUG = os.environ.get("DEBUG") == "true"

# .railway.app cubre el dominio público y la revisión de salud de Railway
ALLOWED_HOSTS = ["localhost", "127.0.0.1", ".railway.app"]

INSTALLED_APPS = ["rest_framework", "hola", "citas"]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
]
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
DATABASES = {}

LANGUAGE_CODE = "es-mx"
TIME_ZONE = "America/Mexico_City"
USE_TZ = True

REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": [],
    "UNAUTHENTICATED_USER": None,
}
