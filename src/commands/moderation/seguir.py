from highrise.models import User, Position


OWNER_ID = "634dc0002878f7dc55944959"


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "seguir"
        self.description = "Seguir um jogador"
        self.cooldown = 2

    async def execute(self, user: User, args: list, message: str):
        if user.id != OWNER_ID:
            return

        target_name = (
            args[0].lstrip("@").lower()
            if args else user.username.lower()
        )

        response = await self.bot.highrise.get_room_users()

        for target, position in response.content:
            if target.username.lower() != target_name:
                continue

            if target.id == getattr(self.bot, "bot_user_id", None):
                return

            if not isinstance(position, Position):
                await self.bot.highrise.send_whisper(
                    user.id,
                    "O jogador precisa estar em pé."
                )
                return

            self.bot.follow_user_id = target.id
            self.bot.last_follow_move = 0

            await self.bot.highrise.walk_to(
                Position(
                    position.x + 1.0,
                    position.y,
                    position.z,
                    position.facing
                )
            )

            await self.bot.highrise.send_whisper(
                user.id,
                f"🤖 Agora estou seguindo @{target.username}!"
            )
            return

        await self.bot.highrise.send_whisper(
            user.id,
            "Jogador não encontrado na sala."
        )
