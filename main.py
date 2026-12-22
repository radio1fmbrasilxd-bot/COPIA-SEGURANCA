import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path in ("/", "/health"):
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Lyra AI Online")
        else:
            self.send_error(404)

    def do_HEAD(self):
        if self.path in ("/", "/health"):
            self.send_response(200)
            self.end_headers()
        else:
            self.send_error(404)


port = int(os.environ.get("PORT", 10000))

server = ThreadingHTTPServer(("0.0.0.0", port), Handler)

print(f"Lyra AI iniciada na porta {port}", flush=True)

server.serve_forever()
