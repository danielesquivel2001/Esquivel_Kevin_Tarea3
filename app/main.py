"""Aplicación didáctica: portal sencillo de pedidos, sin dependencias externas."""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
APP_VERSION = "2.0"

def estado_por_tiempo(milisegundos):
    """Decide si el tiempo de respuesta es aceptable para este ejemplo."""
    if milisegundos < 0:
        raise ValueError("El tiempo no puede ser negativo")
    return "saludable" if milisegundos <= 500 else "revisar"


class Manejador(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/salud":
            self.send_error(404, "Ruta no encontrada")
            return
        respuesta = {
            "aplicacion": "portal-pedidos",
            "estado": "activo",
            "version": APP_VERSION,
            "entorno": os.environ.get("APP_ENV", "local")
        }
        datos = json.dumps(respuesta).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", "8080"))
    print(f"Portal de ejemplo disponible en http://localhost:{puerto}")
    HTTPServer(("0.0.0.0", puerto), Manejador).serve_forever()
