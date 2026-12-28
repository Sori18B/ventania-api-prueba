import time

from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from hola.authentication import ApiKeyAuthentication

MAX_SEGUNDOS = 15


class HolaView(APIView):
    """GET /hola/ sin autenticación."""

    def get(self, request):
        nombre = request.query_params.get("nombre", "mundo")
        return Response({"mensaje": f"Hola {nombre}", "servicio": "ventania-api-prueba"})


class HolaPrivadaView(APIView):
    """GET /hola/privado/ con la llave en x-api-key."""

    authentication_classes = [ApiKeyAuthentication]

    def get(self, request):
        return Response({"mensaje": "Hola, tu llave es correcta"})


class HolaLentaView(APIView):
    """GET /hola/lento/?segundos=3 tarda en contestar, para probar el tiempo máximo."""

    authentication_classes = [ApiKeyAuthentication]

    def get(self, request):
        valor = request.query_params.get("segundos", "3")
        if not (valor.isascii() and valor.isdigit()) or int(valor) > MAX_SEGUNDOS:
            raise ValidationError({"segundos": f"Entero de 0 a {MAX_SEGUNDOS}"})
        time.sleep(int(valor))
        return Response({"mensaje": f"Hola, tardé {valor} segundos"})


class PruebitaView(APIView):
    """GET /pruebita/ sin autenticación."""

    def get(self, request):
        return Response({"mensaje": "Hola desde pruebita"})
