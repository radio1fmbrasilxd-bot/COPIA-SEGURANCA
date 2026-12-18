import os
import sys
import shutil
import subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer
from datetime import datetime


def log(message):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{now}] {message}", flush=True)


# Verificar ferramentas disponíveis
def check_tool(name, command, version_arg):
    path = shutil.which(command)

    if not path:
        log(f"{name} não encontrado no servidor.")
        return

    log(f"{name} encontrado: {path}")

    try:
        result = subprocess.run(
            [path, version_arg],
            capture_output=True,
            text=True,
            timeout=10
        )

        output = result.stdout.strip() or result.stderr.strip()

        if result.returncode == 0 and output:
            log(f"{name}: {output.splitlines()[0]}")
        else:
            log(f"Não foi possível verificar a versão de {name}.")

    except Exception as e:
        log(f"Erro ao verificar {name}: {type(e).__name__}")


log("========== VERIFICANDO FERRAMENTAS ==========")

check_tool("FFmpeg", "ffmpeg", "-version")
check_tool("Node.js", "node", "--version")
check_tool("Deno", "deno", "--version")
check_tool("Bun", "bun", "--version")
check_tool("Java", "java", "-version")

log("========== VERIFICAÇÃO CONCLUÍDA ==========")


log("Starting Highrise bot process...")

bot_process = subprocess.Popen(
    [sys.executable, "-u", "main.py"],
    stdout=sys.stdout,
    stderr=sys.stderr
)

log(f"Bot process started. PID: {bot_process.pid}")


class HealthHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        self.check_health()

    def do_HEAD(self):
        self.check_health()

    def check_health(self):
        exit_code = bot_process.poll()

        if self.path == "/health" and exit_code is None:
            self.send_response(200)
            self.end_headers()

            if self.command != "HEAD":
                self.wfile.write(b"Bot process is running")

        else:
            self.send_response(500)
            self.end_headers()

            if self.command != "HEAD":
                self.wfile.write(b"Bot process is not running")

            if exit_code is not None:
                log(f"Bot process terminated. Exit code: {exit_code}")

    def log_message(self, format, *args):
        log(format % args)


port = int(os.environ.get("PORT", 10000))

server = HTTPServer(("0.0.0.0", port), HealthHandler)

log(f"Health server started on port {port}")

try:
    server.serve_forever()

except KeyboardInterrupt:
    log("Health server interrupted.")

finally:
    log("Stopping bot process...")

    if bot_process.poll() is None:
        bot_process.terminate()
        bot_process.wait(timeout=10)

    log("Web server stopped.")
