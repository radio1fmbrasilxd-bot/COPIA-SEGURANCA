import json
import math
from highrise.models import User


OWNER_ID = "634dc0002878f7dc55944959"


class Command:
    def __init__(self, bot):
        self.bot = bot
        self.name = "a"
        self.description = "Ajustar tempo dos emotes"
        self.cooldown = 0

        if not hasattr(self.bot, "emote_adjustments"):
            self.bot.emote_adjustments = {}

    async def execute(self, user: User, args: list, message: str):
        if user.id != OWNER_ID:
            return

        if not args or not args[0].isdigit():
            await self.bot.highrise.send_whisper(
                user.id, "Use: /a 15 -0.5"
            )
            return

        with open(
            "config/json/emotes.json", "r", encoding="utf-8"
        ) as f:
            emotes = json.load(f)

        index = int(args[0]) - 1

        if not 0 <= index < len(emotes):
            await self.bot.highrise.send_whisper(
                user.id, "Emote não encontrado."
            )
            return

        emote = emotes[index]
        emote_id = emote["id"]
        duration = float(emote["duration"])

        adjustment = self.bot.emote_adjustments.get(
            emote_id, 0.0
        )

        if len(args) > 1:
            try:
                adjustment = float(args[1].replace(",", "."))
            except ValueError:
                await self.bot.highrise.send_whisper(
                    user.id, "Ajuste inválido."
                )
                return

            if not math.isfinite(adjustment) or duration + adjustment < 0.5:
                await self.bot.highrise.send_whisper(
                    user.id, "Tempo inválido. Mínimo: 0.5s."
                )
                return

            self.bot.emote_adjustments[emote_id] = adjustment

        new_duration = duration + adjustment

        await self.bot.highrise.send_whisper(
            user.id,
            f"🎭 {index + 1} - {emote['name']}\n"
            f"⏱️ Original: {duration:.2f}s\n"
            f"⚙️ Ajuste: {adjustment:+.2f}s\n"
            f"✅ Atual: {new_duration:.2f}s"
        )
