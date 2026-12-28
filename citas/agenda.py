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
        # gunicorn atiende con varios hilos: dos personas no pueden ganar el mismo horario
        self._lock = Lock()

    def disponibles(self, fecha: date) -> list[str]:
        """Horarios libres. Vacío en fin de semana, en el pasado o con el día lleno."""
        if fecha < timezone.localdate() or fecha.weekday() >= SABADO:
            return []
        dia = fecha.isoformat()
        ocupados = {cita["hora"] for cita in self._citas.copy().values() if cita["fecha"] == dia}
        return [hora for hora in HORARIOS if hora not in ocupados]

    def crear(self, nombre: str, fecha: date, hora: str) -> dict:
        with self._lock:
            if hora not in self.disponibles(fecha):
                raise HorarioNoDisponible
            folio = f"CITA-{len(self._citas) + 1:04d}"
            cita = {"folio": folio, "nombre": nombre, "fecha": fecha.isoformat(), "hora": hora}
            self._citas[folio] = cita
            return cita

    def buscar(self, folio: str) -> dict | None:
        return self._citas.get(folio.strip().upper())


agenda = Agenda()
