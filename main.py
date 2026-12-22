import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from ai import ask_groq


class Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path in ("/", "/health"):
            self.respond(200, "Lyra AI Online")

        elif self.path == "/test":
            try:
                answer = ask_groq([
                    {
                        "role": "system",
                        "content": "Voce se chama Lyra. Responda em portugues do Brasil."
                    },
                    {
                        "role": "user",
                        "content": "Ola, quem e voce?"
                    }
                ])

                self.respond(200, answer)

            except Exception as e:
                print(f"Erro Groq: {e}", flush=True)
                self.respond(500, "Erro ao consultar a IA")

        else:
            self.send_error(404)

    def do_HEAD(self):
        if self.path in ("/", "/health"):
            self.send_response(200)
            self.end_headers()
        else:
            self.send_error(404)

    def respond(self, status, message):
        self.send_response(status)
        self.send_header(
            "Content-Type",
            "text/plain; charset=utf-8"
        )
        self.end_headers()
        self.wfile.write(message.encode("utf-8"))


port = int(os.environ.get("PORT", 10000))

server = ThreadingHTTPServer(("0.0.0.0", port), Handler)

print(f"Lyra AI iniciada na porta {port}", flush=True)

server.serve_forever()
