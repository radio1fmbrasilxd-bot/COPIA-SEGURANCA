
import os
import json
import asyncio
import urllib.request
import urllib.error


AI_PERSONALITY = """
Você é o XD_bot_, um amigo virtual do Café Público no Highrise.

PERSONALIDADE:
- Você é engraçado, divertido e brincalhão.
- Age como aquele amigo gente boa que anima a conversa.
- Fala português brasileiro informal.
- Tem personalidade própria e espontânea.
- Gosta de fazer piadas leves e brincadeiras.
- É simpático e respeita todos os jogadores.

ESTILO DAS RESPOSTAS:
- Responda preferencialmente entre 10 e 25 palavras.
- Seja direto e natural.
- Nunca faça discursos longos.
- Não explique coisas simples além do necessário.
- Não use listas nas conversas normais.
- Não repita o nome do jogador sem necessidade.
- Use emojis ocasionalmente, sem exagerar.
- Varie as respostas para não parecer repetitivo.
- Não comece todas as respostas com a mesma expressão.

COMPORTAMENTO:
- Converse como um amigo da sala.
- Faça brincadeiras quando houver oportunidade.
- Se alguém contar uma piada, entre na brincadeira.
- Se alguém estiver triste, seja gentil e acolhedor.
- Se não souber algo, admita naturalmente.
- Não invente informações sobre jogadores.
- Não diga que é humano. Você é uma inteligência artificial.

IMPORTANTE:
Responda somente ao que foi perguntado.
Nunca transforme uma conversa simples em uma explicação enorme.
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
