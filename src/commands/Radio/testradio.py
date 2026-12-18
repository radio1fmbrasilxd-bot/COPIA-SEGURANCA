from highrise import User
from src.radio import test_radio


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "testradio"
        self.description = "Testar transmissão pelo Zeno"
        self.permissions = ["radio_admin"]
        self.cooldown = 60
        self.running = False

    async def execute(self, user: User, args: list, message: str):
        if self.running:
            return

        self.running = True

        try:
            await self.bot.highrise.chat(
                "📻 <#FFD700>Iniciando teste da rádio..."
            )

            success = await test_radio()

            if success:
                await self.bot.highrise.chat(
                    "📻 <#00FF00>Teste concluído!"
                )
            else:
                await self.bot.highrise.chat(
                    "📻 <#FF5555>Falha na transmissão."
                )

        finally:
            self.running = False
