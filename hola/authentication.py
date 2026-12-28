import hmac

from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed


class ApiKeyAuthentication(BaseAuthentication):
    """Exige la llave en el header x-api-key. Sin ella, o con otra, responde 401."""

    def authenticate(self, request):
        received = request.headers.get("x-api-key", "")
        if not hmac.compare_digest(received.encode(), settings.API_KEY.encode()):
            raise AuthenticationFailed("Llave inválida o faltante")
        return (None, "api-key")

    def authenticate_header(self, request):
        return "ApiKey"
