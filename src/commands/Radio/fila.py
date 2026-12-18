from highrise import User


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "fila"
        self.description = "Mostrar a fila de músicas"
        self.cooldown = 5

        if not hasattr(bot, "radio_queue"):
            bot.radio_queue = []

    async def execute(self, user: User, args: list, message: str):
        queue = self.bot.radio_queue

        if not queue:
            await self.bot.highrise.chat(
                "🎵 A fila de músicas está vazia."
            )
            return

        lines = ["🎵 <#DDA0DD>PRÓXIMAS MÚSICAS"]

        for index, item in enumerate(queue[:3], start=1):
            lines.append(
                f"<#FFD700>{index}. <#FFFFFF>{item['song'][:30]}\n"
                f"<#DDA0DD>Pedido: @{item['username']}"
            )

        if len(queue) > 3:
            lines.append(
                f"<#FFFFFF>🎶 + {len(queue) - 3} músicas na fila."
            )

        await self.bot.highrise.chat("\n".join(lines))
