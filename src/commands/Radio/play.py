from highrise import User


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
                "Use /play seguido do nome da música."
            )
            return

        song = " ".join(args).strip()
        queue = self.bot.radio_queue

        user_requests = sum(
            1 for item in queue
            if item["user_id"] == user.id
        )

        if user_requests >= 2:
            await self.bot.highrise.send_whisper(
                user.id,
                "Você já tem 2 músicas na fila."
            )
            return

        if any(
            item["song"].casefold() == song.casefold()
            for item in queue
        ):
            await self.bot.highrise.send_whisper(
                user.id,
                "Essa música já está na fila."
            )
            return

        queue.append({
            "song": song,
            "user_id": user.id,
            "username": user.username
        })

        await self.bot.highrise.send_whisper(
            user.id,
            f"🎵 Música adicionada! Posição: {len(queue)}."
        )
