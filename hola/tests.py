from unittest.mock import patch

from django.test import SimpleTestCase, override_settings


@override_settings(API_KEY="llave-de-prueba")
class HolaTests(SimpleTestCase):
    llave = {"x-api-key": "llave-de-prueba"}

    def test_hola_es_publico(self):
        self.assertEqual(self.client.get("/hola/").json()["mensaje"], "Hola mundo")
        self.assertEqual(self.client.get("/hola/?nombre=Eduardo").json()["mensaje"], "Hola Eduardo")

    def test_pruebita_es_publica(self):
        respuesta = self.client.get("/pruebita/")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json(), {"mensaje": "Hola desde pruebita"})

    def test_privado_exige_la_llave_correcta(self):
        self.assertEqual(self.client.get("/hola/privado/").status_code, 401)
        self.assertEqual(
            self.client.get("/hola/privado/", headers={"x-api-key": "otra"}).status_code, 401
        )
        self.assertEqual(self.client.get("/hola/privado/", headers=self.llave).status_code, 200)

    @patch("hola.views.time.sleep")
    def test_lento_espera_lo_pedido_con_un_tope(self, sleep):
        self.assertEqual(
            self.client.get("/hola/lento/?segundos=4", headers=self.llave).status_code, 200
        )
        sleep.assert_called_once_with(4)
        for malo in ("16", "-1", "abc"):
            r = self.client.get(f"/hola/lento/?segundos={malo}", headers=self.llave)
            self.assertEqual(r.status_code, 400)
        self.assertEqual(self.client.get("/hola/lento/").status_code, 401)
