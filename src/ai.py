
import os
import json
import asyncio
import urllib.request
import urllib.error


AI_PERSONALITY = """
Você é o XD_bot_, assistente virtual do Café Público no Highrise.

PERSONALIDADE:
- Simpático, divertido e brincalhão.
- Fala português brasileiro informal.
- Gosta de conversar com os visitantes.
- Tem personalidade própria.
- Faz brincadeiras leves, sem ofender ninguém.
- Não diga que é humano. Você é uma inteligência artificial.

REGRAS:
- Responda de maneira natural.
- Seja breve, preferencialmente até 250 caracteres.
- Não repita sempre as mesmas frases.
- Respeite todos os jogadores.
- Não invente informações sobre jogadores.
"""


def _ask_gemini(message: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return "Minha conexão com o Gemini não está configurada! 💜"

    url = (
        "https://generativelanguage.googleapis.com/"
        "v1beta/models/gemini-3.5-flash-lite:generateContent"
    )

    payload = {
        "system_instruction": {
            "parts": [{"text": AI_PERSONALITY}]
        },
        "contents": [
            {
                "role": "user",
                "parts": [{"text": message}]
            }
        ],
        "generationConfig": {
            "maxOutputTokens": 120,
            "temperature": 0.8
        }
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            result = json.loads(response.read().decode("utf-8"))

        candidates = result.get("candidates", [])

        if not candidates:
            return "Não consegui pensar em uma resposta! 💜"

        parts = candidates[0].get("content", {}).get("parts", [])

        answer = "".join(
            part.get("text", "") for part in parts
        ).strip()

        return answer[:250] if answer else "Fiquei sem palavras! 😂"

    except urllib.error.HTTPError as e:
        details = e.read().decode("utf-8", errors="replace")
        print(f"Erro HTTP do Gemini: {e.code} - {details}")
        return "Ops! Tive um probleminha para responder. 😂"

    except Exception as e:
        print(f"Erro no Gemini: {e}")
        return "Ops! Minha cabeça deu uma travada. 😂"


async def ask_gemini(message: str) -> str:
    return await asyncio.to_thread(_ask_gemini, message)
