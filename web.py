import os
import sys
import subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer

bot_process = subprocess.Popen([sys.executable, "main.py"])


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.check_health()

    def do_HEAD(self):
        self.check_health()

    def check_health(self):
        if self.path == "/health" and bot_process.poll() is None:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Bot service is running")
        else:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(b"Bot process is not running")


port = int(os.environ.get("PORT", 10000))
server = HTTPServer(("0.0.0.0", port), HealthHandler)

print("Health server started.")

try:
    server.serve_forever()
finally:
    bot_process.terminate()
