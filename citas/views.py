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
    """GET /citas/{folio}/: la cita, o 404 si el folio no existe."""

    authentication_classes = [ApiKeyAuthentication]

    def get(self, request, folio):
        cita = agenda.buscar(folio)
        if cita is None:
            raise NotFound("No existe una cita con ese folio")
        return Response(cita)
