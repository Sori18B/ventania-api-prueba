from rest_framework import serializers, status
from rest_framework.exceptions import APIException, NotFound
from rest_framework.response import Response
from rest_framework.views import APIView

from citas.agenda import HorarioNoDisponible, agenda
from hola.authentication import ApiKeyAuthentication


class FechaSerializer(serializers.Serializer):
    fecha = serializers.DateField()


class CitaSerializer(FechaSerializer):
    nombre = serializers.CharField(max_length=100)
    hora = serializers.TimeField(input_formats=["%H:%M"], format="%H:%M")


class HorarioOcupado(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "Ese horario no está disponible"


def _como_texto(datos: dict) -> dict:
    """Fecha y hora como texto, igual que las guarda la agenda."""
    textos = dict(datos)
    if "fecha" in textos:
        textos["fecha"] = textos["fecha"].isoformat()
    if "hora" in textos:
        textos["hora"] = textos["hora"].strftime("%H:%M")
    return textos


class HorariosView(APIView):
    """GET /citas/horarios/?fecha=AAAA-MM-DD: horarios libres de ese día."""

    authentication_classes = [ApiKeyAuthentication]

    def get(self, request):
        datos = FechaSerializer(data=request.query_params)
        datos.is_valid(raise_exception=True)
        fecha = datos.validated_data["fecha"]
        return Response({"fecha": fecha.isoformat(), "horarios": agenda.disponibles(fecha)})


class CitasView(APIView):
    """POST /citas/ con nombre, fecha y hora: 201 con folio, o 409 si ya no está libre."""

    authentication_classes = [ApiKeyAuthentication]

    def post(self, request):
        datos = CitaSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        cita = datos.validated_data
        try:
            creada = agenda.crear(cita["nombre"], cita["fecha"], cita["hora"].strftime("%H:%M"))
        except HorarioNoDisponible as error:
            raise HorarioOcupado from error
        return Response(creada, status=status.HTTP_201_CREATED)


class CitaView(APIView):
    """
    /citas/{folio}/: GET la consulta, PUT la reemplaza (pide todos los campos), PATCH cambia solo
    los que lleguen y DELETE la cancela (204 sin cuerpo). 404 si el folio no existe.
    """

    authentication_classes = [ApiKeyAuthentication]

    def get(self, request, folio):
        return Response(self._existente(agenda.buscar(folio)))

    def put(self, request, folio):
        return self._cambiar(request, folio, partial=False)

    def patch(self, request, folio):
        return self._cambiar(request, folio, partial=True)

    def delete(self, request, folio):
        self._existente(agenda.cancelar(folio))
        return Response(status=status.HTTP_204_NO_CONTENT)

    def _cambiar(self, request, folio, partial):
        datos = CitaSerializer(data=request.data, partial=partial)
        datos.is_valid(raise_exception=True)
        try:
            cita = agenda.cambiar(folio, _como_texto(datos.validated_data))
        except HorarioNoDisponible as error:
            raise HorarioOcupado from error
        return Response(self._existente(cita))

    @staticmethod
    def _existente(resultado):
        if not resultado:
            raise NotFound("No existe una cita con ese folio")
        return resultado
