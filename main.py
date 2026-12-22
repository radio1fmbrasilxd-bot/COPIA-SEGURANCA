import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
from ai import list_google_models


def check_models():

    try:
        print("Consultando modelos Google...", flush=True)

        models = list_google_models()

        for model in models:
            print(f"Modelo: {model}", flush=True)

        print("Consulta concluida.", flush=True)

    except Exception as e:
        print(f"Erro Google: {e}", flush=True)


class Handler(BaseHTTPRequestHandler):

    def do_GET(self):

        path = urlparse(self.path).path

        if path in ("/", "/health"):

            self.send_response(200)
            self.send_header(
                "Content-Type",
                "text/plain; charset=utf-8"
            )
            self.end_headers()
            self.wfile.write(b"Lyra AI Online")

        else:
            self.send_error(404)

    def do_HEAD(self):

        path = urlparse(self.path).path

        if path in ("/", "/health"):
            self.send_response(200)
            self.end_headers()

        else:
            self.send_error(404)


port = int(os.environ.get("PORT", 10000))

server = ThreadingHTTPServer(
    ("0.0.0.0", port),
    Handler
)

print(f"Lyra AI iniciada na porta {port}", flush=True)

threading.Thread(
    target=check_models,
    daemon=True
).start()

server.serve_forever()
