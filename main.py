import asyncio

from highrise import BaseBot
from highrise.__main__ import BotDefinition, main

from config import ROOM_ID, BOT_TOKEN, ADMIN_ID
from hunter import Hunter


class Bot(BaseBot):

    def __init__(self):
        super().__init__()

        self.bot_id = None
        self.hunter = Hunter(self)

    async def on_start(self, session_metadata):

        self.bot_id = session_metadata.user_id

        await self.hunter.stop()

        try:
            await self.hunter.sync()

        except Exception as e:
            print(f"[SALA] Erro: {e}", flush=True)

        print("👹 Caçador conectado!", flush=True)

    async def on_chat(self, user, message):

        if user.id != ADMIN_ID:
            return

        text = message.strip().lower()

        if text == "/cacar":

            await self.highrise.chat(
                "👹 Vocês têm 5 segundos para fugir!"
            )

            await self.hunter.start()

        elif text == "/parar":

            await self.hunter.stop()

            await self.highrise.chat(
                "Caçada encerrada."
            )

    async def on_user_move(self, user, destination):

        self.hunter.update(user, destination)

    async def on_user_join(self, user, position):

        self.hunter.update(user, position)

    async def on_user_leave(self, user):

        self.hunter.positions.pop(user.id, None)
        self.hunter.names.pop(user.id, None)

        if self.hunter.target_id == user.id:
            self.hunter.target_id = None


if __name__ == "__main__":

    asyncio.run(
        main([
            BotDefinition(
                Bot(),
                ROOM_ID,
                BOT_TOKEN
            )
        ])
    )
