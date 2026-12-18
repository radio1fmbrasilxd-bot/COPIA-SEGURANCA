from highrise.models import User


OWNER_ID = "634dc0002878f7dc55944959"


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "para"
        self.description = "Parar de seguir um jogador"
        self.cooldown = 0

    async def execute(self, user: User, args: list, message: str):
        if user.id != OWNER_ID:
            return

        self.bot.follow_user_id = None
        self.bot.last_follow_move = 0

        await self.bot.highrise.send_whisper(
            user.id,
            "🤖 Parei de seguir!"
        )
