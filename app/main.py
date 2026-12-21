from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os

APP_NAME = "portal-pedidos"
APP_VERSION = os.getenv("APP_VERSION", "1.0").strip() or "1.0"
DEFAULT_LIMITS = {
    "1.0": 10,
    "2.0": 20,
}


def get_app_version() -> str:
    env_version = os.getenv("APP_VERSION", "").strip()
    return env_version or APP_VERSION


def modo_mantenimiento_activo() -> bool:
    return os.getenv("MAINTENANCE_MODE", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def estado_por_tiempo(tiempo_ms: float) -> str:
    if tiempo_ms < 0:
        raise ValueError("El tiempo de respuesta no puede ser negativo")
    return "saludable" if tiempo_ms <= 500 else "revisar"


def obtener_limite_pedidos(version: str | None = None) -> int:
    app_version = (version or get_app_version()).strip()
    raw = os.getenv("LIMITE_PEDIDOS", "").strip()
    if raw:
        try:
            value = int(raw)
            if value >= 0:
                return value
        except ValueError:
            pass
    return DEFAULT_LIMITS.get(app_version, 20)


def payload_salud() -> tuple[int, dict]:
    en_mantenimiento = modo_mantenimiento_activo()
    payload = {
        "aplicacion": APP_NAME,
        "estado": "mantenimiento" if en_mantenimiento else "activo",
        "version": get_app_version(),
        "entorno": os.getenv("APP_ENV", "dev"),
    }
    return (503 if en_mantenimiento else 200), payload


def payload_limite_pedidos() -> dict:
    version = get_app_version()
    return {
        "aplicacion": APP_NAME,
        "version": version,
        "entorno": os.getenv("APP_ENV", "dev"),
        "limite_pedidos": obtener_limite_pedidos(version),
    }


class Manejador(BaseHTTPRequestHandler):
    def _enviar_json(self, codigo: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        ruta = self.path.split("?", 1)[0]

        if ruta == "/salud":
            codigo, payload = payload_salud()
            self._enviar_json(codigo, payload)
            return

        if ruta == "/pedidos/limite":
            self._enviar_json(200, payload_limite_pedidos())
            return

        self._enviar_json(404, {"error": "no_encontrado", "ruta": ruta})

    def log_message(self, format: str, *args) -> None:
        return


def crear_servidor(host: str = "0.0.0.0", port: int = 8080) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), Manejador)


def main() -> None:
    port = int(os.getenv("PORT", "8080"))
    server = crear_servidor("0.0.0.0", port)
    try:
        server.serve_forever()
    finally:
        server.server_close()


if __name__ == "__main__":
    main()