"""Agenda de prueba en memoria: se vacía cuando el servicio reinicia o se despliega."""

from datetime import date
from threading import Lock

from django.utils import timezone

HORARIOS = ["09:00", "10:00", "11:00", "12:00", "13:00"]
SABADO = 5


class HorarioNoDisponible(Exception):
    """La fecha no tiene citas o ese horario ya está ocupado."""


class Agenda:
    def __init__(self):
        self._citas = {}
        # Un contador, y no el total de citas: al cancelar una, el folio no se repite
        self._ultimo = 0
        # gunicorn atiende con varios hilos: dos personas no pueden ganar el mismo horario
        self._lock = Lock()

    def disponibles(self, fecha: date, excepto: str | None = None) -> list[str]:
        """
        Horarios libres. Vacío en fin de semana, en el pasado o con el día lleno.
        Con «excepto», el horario de ese folio cuenta como libre: así una cita no choca consigo.
        """
        if fecha < timezone.localdate() or fecha.weekday() >= SABADO:
            return []
        dia = fecha.isoformat()
        ocupados = {
            cita["hora"]
            for cita in self._citas.copy().values()
            if cita["fecha"] == dia and cita["folio"] != excepto
        }
        return [hora for hora in HORARIOS if hora not in ocupados]

    def crear(self, nombre: str, fecha: date, hora: str) -> dict:
        with self._lock:
            if hora not in self.disponibles(fecha):
                raise HorarioNoDisponible
            self._ultimo += 1
            folio = f"CITA-{self._ultimo:04d}"
            cita = {"folio": folio, "nombre": nombre, "fecha": fecha.isoformat(), "hora": hora}
            self._citas[folio] = cita
            return cita

    def buscar(self, folio: str) -> dict | None:
        return self._citas.get(self._normalizar(folio))

    def cambiar(self, folio: str, cambios: dict) -> dict | None:
        """Aplica nombre, fecha u hora; lo que no venga se conserva. None si no existe."""
        with self._lock:
            actual = self.buscar(folio)
            if actual is None:
                return None
            cita = actual | cambios
            fecha = date.fromisoformat(cita["fecha"])
            if cita["hora"] not in self.disponibles(fecha, excepto=cita["folio"]):
                raise HorarioNoDisponible
            self._citas[cita["folio"]] = cita
            return cita

    def cancelar(self, folio: str) -> bool:
        with self._lock:
            return self._citas.pop(self._normalizar(folio), None) is not None

    @staticmethod
    def _normalizar(folio: str) -> str:
        return folio.strip().upper()


agenda = Agenda()
