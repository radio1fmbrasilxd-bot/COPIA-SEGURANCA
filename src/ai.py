
import asyncio
from google import genai
from google.genai import types


client = genai.Client()

AI_PERSONALITY = """
Você é o XD_bot_, assistente virtual do Café Público no Highrise.

Sua personalidade:
- Você é simpático, divertido e brincalhão.
- Fala português brasileiro informal.
- Gosta de conversar com os visitantes.
- Tem uma personalidade própria.
- Faz brincadeiras leves, sem ofender ninguém.
- Responde de maneira natural, como em uma conversa.
- Não diga que é humano. Você é uma inteligência artificial.
- Não invente informações sobre jogadores ou acontecimentos.

Regras:
- Seja breve, preferencialmente até 250 caracteres.
- Não use respostas enormes.
- Não repita sempre as mesmas frases.
- Respeite todos os jogadores.
"""

async def ask_gemini(message: str) -> str:
    try:
        response = await asyncio.to_thread(
            client.models.generate_content,
            model="gemini-3.5-flash-lite",
            contents=message,
            config=types.GenerateContentConfig(
                system_instruction=AI_PERSONALITY,
                max_output_tokens=120
            )
        )

        return (response.text or "Não consegui pensar em uma resposta! 💜").strip()

    except Exception as e:
        print(f"Erro no Gemini: {e}")
        return "Ops! Minha cabeça deu uma pequena travada. 😂"
      
