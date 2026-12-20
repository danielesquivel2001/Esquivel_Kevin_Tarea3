import json
import os
import threading
import unittest
from http.server import HTTPServer
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import urlopen

from app.main import (
    APP_VERSION,
    Manejador,
    estado_por_tiempo,
    modo_mantenimiento_activo,
    obtener_limite_pedidos,
    payload_limite_pedidos,
)


class PruebasEstado(unittest.TestCase):
    def test_respuesta_rapida(self):
        self.assertEqual(estado_por_tiempo(200), "saludable")

    def test_limite_aceptable(self):
        self.assertEqual(estado_por_tiempo(500), "saludable")

    def test_respuesta_lenta(self):
        self.assertEqual(estado_por_tiempo(750), "revisar")

    def test_rechaza_tiempo_negativo(self):
        with self.assertRaises(ValueError):
            estado_por_tiempo(-1)

    def test_supera_limite_aceptable(self):
        self.assertEqual(estado_por_tiempo(501), "revisar")


class PruebasMantenimiento(unittest.TestCase):
    def _consultar_ruta(self, ruta: str):
        servidor = HTTPServer(("127.0.0.1", 0), Manejador)
        puerto = servidor.server_address[1]
        hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
        hilo.start()
        try:
            url = f"http://127.0.0.1:{puerto}{ruta}"
            try:
                with urlopen(url, timeout=3) as resp:
                    return resp.status, json.loads(resp.read().decode("utf-8"))
            except HTTPError as exc:
                return exc.code, json.loads(exc.read().decode("utf-8"))
        finally:
            servidor.shutdown()
            servidor.server_close()

    def _consultar_salud(self):
        return self._consultar_ruta("/salud")

    def test_salud_sin_variable_mantenimiento(self):
        env_limpio = {k: v for k, v in os.environ.items() if k != "MAINTENANCE_MODE"}
        with patch.dict(os.environ, env_limpio, clear=True):
            self.assertFalse(modo_mantenimiento_activo())
            codigo, cuerpo = self._consultar_salud()
            self.assertEqual(codigo, 200)
            self.assertEqual(cuerpo["estado"], "activo")
            self.assertEqual(cuerpo["version"], APP_VERSION)

    def test_salud_mantenimiento_false(self):
        with patch.dict(os.environ, {"MAINTENANCE_MODE": "false"}, clear=False):
            self.assertFalse(modo_mantenimiento_activo())
            codigo, cuerpo = self._consultar_salud()
            self.assertEqual(codigo, 200)
            self.assertEqual(cuerpo["estado"], "activo")

    def test_salud_mantenimiento_true(self):
        with patch.dict(os.environ, {"MAINTENANCE_MODE": "true"}, clear=False):
            self.assertTrue(modo_mantenimiento_activo())
            codigo, cuerpo = self._consultar_salud()
            self.assertEqual(codigo, 503)
            self.assertEqual(cuerpo["estado"], "mantenimiento")


class PruebasLimitePedidos(PruebasMantenimiento):
    def test_limite_predeterminado_1_0(self):
        env_limpio = {k: v for k, v in os.environ.items() if k != "LIMITE_PEDIDOS"}
        env_limpio["APP_VERSION"] = "1.0"
        with patch.dict(os.environ, env_limpio, clear=True):
            self.assertEqual(obtener_limite_pedidos("1.0"), 10)
            codigo, cuerpo = self._consultar_ruta("/pedidos/limite")
            self.assertEqual(codigo, 200)
            self.assertEqual(cuerpo["version"], "1.0")
            self.assertEqual(cuerpo["limite_pedidos"], 10)

    def test_limite_predeterminado_2_0(self):
        env_limpio = {k: v for k, v in os.environ.items() if k != "LIMITE_PEDIDOS"}
        env_limpio["APP_VERSION"] = "2.0"
        with patch.dict(os.environ, env_limpio, clear=True):
            self.assertEqual(obtener_limite_pedidos("2.0"), 20)
            codigo, cuerpo = self._consultar_ruta("/pedidos/limite")
            self.assertEqual(codigo, 200)
            self.assertEqual(cuerpo["version"], "2.0")
            self.assertEqual(cuerpo["limite_pedidos"], 20)

    def test_limite_pedidos_tiene_prioridad(self):
        with patch.dict(
            os.environ,
            {
                "APP_VERSION": "2.0",
                "APP_ENV": "dev",
                "LIMITE_PEDIDOS": "5",
            },
            clear=False,
        ):
            self.assertEqual(obtener_limite_pedidos("2.0"), 5)
            payload = payload_limite_pedidos()
            self.assertEqual(payload["limite_pedidos"], 5)
            codigo, cuerpo = self._consultar_ruta("/pedidos/limite")
            self.assertEqual(codigo, 200)
            self.assertEqual(cuerpo["limite_pedidos"], 5)
            self.assertEqual(cuerpo["entorno"], "dev")

    def test_limite_invalido_usa_predeterminado(self):
        with patch.dict(
            os.environ,
            {"APP_VERSION": "1.0", "LIMITE_PEDIDOS": "abc"},
            clear=False,
        ):
            self.assertEqual(obtener_limite_pedidos("1.0"), 10)


if __name__ == "__main__":
    unittest.main()