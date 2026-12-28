from datetime import date
from unittest.mock import patch

from django.test import SimpleTestCase, override_settings

from citas.agenda import HORARIOS, Agenda

LUNES = "2027-01-11"
SABADO = "2027-01-16"


@override_settings(API_KEY="llave-de-prueba")
class CitasTests(SimpleTestCase):
    llave = {"x-api-key": "llave-de-prueba"}

    def setUp(self):
        # Cada prueba empieza con la agenda vacía y con «hoy» fijo
        for parche in (
            patch("citas.views.agenda", Agenda()),
            patch("citas.agenda.timezone.localdate", return_value=date(2027, 1, 8)),
        ):
            parche.start()
            self.addCleanup(parche.stop)

    def get(self, ruta):
        return self.client.get(ruta, headers=self.llave)

    def crear(self, **cambios):
        cuerpo = {"nombre": "Eduardo", "fecha": LUNES, "hora": "10:00"} | cambios
        return self.client.post(
            "/citas/", cuerpo, content_type="application/json", headers=self.llave
        )

    def test_exige_la_llave(self):
        self.assertEqual(self.client.get(f"/citas/horarios/?fecha={LUNES}").status_code, 401)
        self.assertEqual(self.client.post("/citas/").status_code, 401)
        self.assertEqual(self.client.get("/citas/CITA-0001/").status_code, 401)

    def test_agendar_da_un_folio_que_se_puede_consultar(self):
        creada = self.crear(hora="9:00")
        self.assertEqual(creada.status_code, 201)
        self.assertEqual(
            creada.json(),
            {"folio": "CITA-0001", "nombre": "Eduardo", "fecha": LUNES, "hora": "09:00"},
        )
        self.assertEqual(self.get("/citas/cita-0001/").json(), creada.json())

    def test_un_horario_tomado_ya_no_se_ofrece_ni_se_repite(self):
        self.assertEqual(self.get(f"/citas/horarios/?fecha={LUNES}").json()["horarios"], HORARIOS)
        self.crear()
        libres = self.get(f"/citas/horarios/?fecha={LUNES}").json()["horarios"]
        self.assertNotIn("10:00", libres)
        self.assertEqual(self.crear(nombre="Ana").status_code, 409)

    def test_sin_horarios_en_fin_de_semana_ni_en_el_pasado(self):
        for fecha in (SABADO, "2027-01-07"):
            self.assertEqual(self.get(f"/citas/horarios/?fecha={fecha}").json()["horarios"], [])
            self.assertEqual(self.crear(fecha=fecha).status_code, 409)

    def test_datos_incorrectos_responden_400(self):
        self.assertEqual(self.get("/citas/horarios/").status_code, 400)
        for malo in ({"nombre": ""}, {"fecha": "11/01/2027"}, {"hora": "diez"}):
            self.assertEqual(self.crear(**malo).status_code, 400)

    def test_un_folio_que_no_existe_responde_404(self):
        self.assertEqual(self.get("/citas/CITA-9999/").status_code, 404)
