from highrise import User
from src.youtube import search_music
from urllib.error import HTTPError
import json


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "play"
        self.description = "Solicitar uma música"
        self.cooldown = 5

        if not hasattr(bot, "radio_queue"):
            bot.radio_queue = []

    async def execute(self, user: User, args: list, message: str):
        if not args:
            await self.bot.highrise.send_whisper(
                user.id,
                "Use /play seguido do nome ou link da música."
            )
            return

        query = " ".join(args).strip()
        queue = self.bot.radio_queue

        if sum(
            1 for item in queue
            if item["user_id"] == user.id
        ) >= 3:
            await self.bot.highrise.send_whisper(
                user.id,
                "Você já tem 3 músicas na fila."
            )
            return

        try:
            music = await search_music(query)

        except ValueError as e:
            await self.bot.highrise.send_whisper(
                user.id,
                f"❌ {e}"
            )
            return

        except HTTPError as e:
            print(f"YouTube HTTP Error: {e.code}")

            try:
                details = json.loads(e.read().decode("utf-8"))
                error = details.get("error", {})

                print(f"YouTube status: {error.get('status')}")

                for item in error.get("errors", []):
                    print(f"YouTube motivo: {item.get('reason')}")

                for item in error.get("details", []):
                    print(f"YouTube detalhe: {item.get('reason')}")

            except Exception:
                print("Não foi possível ler os detalhes do erro.")

            await self.bot.highrise.send_whisper(
                user.id,
                f"❌ Erro na pesquisa: {e.code}"
            )
            return

        except Exception as e:
            print(f"Erro na pesquisa do YouTube: {type(e).__name__}")

            await self.bot.highrise.send_whisper(
                user.id,
                "❌ Pesquisa indisponível. Tente novamente mais tarde."
            )
            return

        if sum(
            1 for item in queue
            if item["user_id"] == user.id
        ) >= 3:
            await self.bot.highrise.send_whisper(
                user.id,
                "Você já tem 3 músicas na fila."
            )
            return

        if any(
            item.get("video_id") == music["id"]
            for item in queue
        ):
            await self.bot.highrise.send_whisper(
                user.id,
                "Essa música já está na fila."
            )
            return

        queue.append({
            "song": music["title"],
            "video_id": music["id"],
            "duration": music["duration"],
            "url": music["url"],
            "audio_query": music["title"],
            "user_id": user.id,
            "username": user.username
        })

        minutes, seconds = divmod(music["duration"], 60)

        await self.bot.highrise.send_whisper(
            user.id,
            f"🎵 <#DDA0DD>MÚSICA ADICIONADA!\n"
            f"<#FFFFFF>{music['title'][:60]}\n"
            f"<#FFD700>Duração: {minutes}:{seconds:02d}\n"
            f"<#00FFFF>Posição na fila: {len(queue)}"
        )
