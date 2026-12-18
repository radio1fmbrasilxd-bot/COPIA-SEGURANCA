from highrise import User
from src.audio import get_audio_source
from src.radio import play_music


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "testaudio"
        self.description = "Testar fonte de áudio"
        self.permissions = ["radio_admin"]
        self.cooldown = 60
        self.running = False

    async def execute(self, user: User, args: list, message: str):
        if self.running:
            return

        if not args:
            await self.bot.highrise.send_whisper(
                user.id,
                "Use /testaudio seguido do nome ou link da música."
            )
            return

        self.running = True

        try:
            query = " ".join(args)

            await self.bot.highrise.chat(
                "📻 <#FFD700>Localizando áudio..."
            )

            audio_source = await get_audio_source(query)

            print("[RADIO] Áudio localizado!", flush=True)

            await self.bot.highrise.chat(
                "🎵 <#00FF00>Áudio encontrado! Testando..."
            )

            success = await play_music(audio_source, 60)

            if success:
                await self.bot.highrise.chat(
                    "📻 <#00FF00>Teste concluído!"
                )
            else:
                await self.bot.highrise.chat(
                    "📻 <#FF5555>Falha na reprodução."
                )

        except Exception as e:
            print(
                f"[RADIO] Erro de áudio: {e}",
                flush=True
            )

            await self.bot.highrise.chat(
                "📻 <#FF5555>Não foi possível acessar o áudio."
            )

        finally:
            self.running = False
