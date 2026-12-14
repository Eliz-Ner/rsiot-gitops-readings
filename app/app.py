"""Сервис телеметрии «СмартДома» readings (РСиОТ, ЛР 7, вариант 44).

Принимает показания датчиков (POST /readings) и отдаёт последние (GET /readings).
GET / показывает версию сборки: по ней видно, что в кластер приехал новый образ.
Только стандартная библиотека Python, конфигурация через переменные окружения.
Хранилище в памяти процесса: сервис демонстрационный, данные между репликами не общие.
"""
import json
import os
import signal
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

APP_NAME = "readings"
MESSAGE = "readings v1"            # меняется для демонстрации полного пути коммита
APP_VERSION = os.getenv("APP_VERSION", "dev")
PORT = int(os.getenv("APP_PORT", "8124"))
VARIANT = os.getenv("STU_VARIANT", "44")
SLUG = os.getenv("STU_SLUG", "230263-v44")
MAX_READINGS = 1000

_lock = threading.Lock()
_readings = []


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def log(msg, **fields):
    print(json.dumps({"ts": now(), "app": APP_NAME, "msg": msg, **fields}, ensure_ascii=False), flush=True)


def info():
    return {"app": APP_NAME, "message": MESSAGE, "version": APP_VERSION,
            "variant": VARIANT, "slug": SLUG, "pod": os.getenv("HOSTNAME", "")}


class Handler(BaseHTTPRequestHandler):
    server_version = "readings"

    def log_message(self, fmt, *args):
        log("request", line=fmt % args)

    def _send(self, code, body):
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/healthz":
            return self._send(200, {"status": "ok"})
        if self.path == "/":
            return self._send(200, info())
        if self.path == "/readings":
            with _lock:
                data = list(_readings)
            return self._send(200, {"count": len(data), "readings": data[-50:]})
        return self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/readings":
            return self._send(404, {"error": "not found"})
        try:
            length = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(length) or b"{}")
            reading = {"device": str(body["device"]), "value": float(body["value"]), "ts": now()}
        except (ValueError, KeyError, TypeError):
            return self._send(400, {"error": "expected JSON {\"device\": str, \"value\": number}"})
        with _lock:
            _readings.append(reading)
            del _readings[:-MAX_READINGS]
        return self._send(201, reading)


def make_server(port=PORT):
    return ThreadingHTTPServer(("0.0.0.0", port), Handler)


def main():
    srv = make_server()

    def stop(signum, _frame):
        log("signal received, shutting down", signal=signal.Signals(signum).name)
        threading.Thread(target=srv.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    log("start", port=PORT, version=APP_VERSION, variant=VARIANT, slug=SLUG)
    srv.serve_forever()
    srv.server_close()
    log("stopped")


if __name__ == "__main__":
    main()
