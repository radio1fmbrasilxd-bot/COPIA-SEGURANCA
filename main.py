import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse


class Handler(BaseHTTPRequestHandler):

    def do_GET(self):

        path = urlparse(self.path).path

        if path in ("/", "/health"):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Highrise Monitor Online")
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

print("Highrise Monitor iniciado!", flush=True)

server.serve_forever()
