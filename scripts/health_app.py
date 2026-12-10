"""Минимальный HTTP-сервис с endpoint /health для smoke-теста CI."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class HealthHandler(BaseHTTPRequestHandler):
    """Отдаёт статус приложения по адресу /health."""

    def do_GET(self) -> None:
        """Вернуть JSON со статусом для /health и 404 для остальных путей."""
        if self.path == "/health":
            body = json.dumps(
                {"status": "ok", "service": "payment_app"}, ensure_ascii=False
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
        elif self.path == "/":
            body = "payment_app health service".encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
        else:
            self.send_error(404)
            return
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt: str, *args: object) -> None:
        """Подавить стандартный доступ-лог, чтобы не засорять консоль CI."""
        return


def main() -> None:
    """Запустить HTTP-сервер на порту 8000."""
    server = ThreadingHTTPServer(("0.0.0.0", 8000), HealthHandler)
    print("Health service started on http://localhost:8000/health", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
