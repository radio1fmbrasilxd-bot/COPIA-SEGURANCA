import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
from ai import ask_cloudflare


def test_models():

    models = [
        "@cf/qwen/qwen3-30b-a3b-fp8",
        "@cf/meta/llama-3.1-8b-instruct-fp8-fast",
        "@cf/meta/llama-3.2-3b-instruct",
        "@cf/meta/llama-3.2-1b-instruct",
        "@cf/openai/gpt-oss-20b",
        "@cf/meta/llama-3.1-8b-instruct"
    ]

    for model in models:

        print(f"Testando: {model}", flush=True)

        try:
            answer = ask_cloudflare(
                model,
                [
                    {
                        "role": "user",
                        "content": (
                            "Voce se chama Lyra. "
                            "Apresente-se em portugues "
                            "usando ate 15 palavras."
                        )
                    }
                ]
            )

            print(f"SUCESSO: {model}", flush=True)
            print(f"Resposta: {answer}", flush=True)

        except Exception as e:

            print(f"FALHA: {model} - {e}", flush=True)

    print("Testes Cloudflare concluidos.", flush=True)


class Handler(BaseHTTPRequestHandler):

    def do_GET(self):

        path = urlparse(self.path).path

        if path in ("/", "/health"):

            self.send_response(200)
            self.send_header(
                "Content-Type", "text/plain; charset=utf-8"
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
    target=test_models,
    daemon=True
).start()

server.serve_forever()
