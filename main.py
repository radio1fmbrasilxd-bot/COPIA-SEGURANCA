from highrise import BaseBot
from highrise import __main__
from highrise.__main__ import BotDefinition
from highrise.models import (
    AnchorPosition,
    Position,
    SessionMetadata,
    User
)
from asyncio import run as arun
from config.config import authorization


OWNER_ID = "634dc0002878f7dc55944959"


class Bot(BaseBot):
    def __init__(self):
        super().__init__()

    async def on_start(
        self, session_metadata: SessionMetadata
    ) -> None:
        print("Lyra_XD conectada ao Highrise!")
        print(f"Bot ID: {session_metadata.user_id}")
        print(f"Conexão ID: {session_metadata.connection_id}")
        print(f"Rate Limits: {session_metadata.rate_limits}")

    async def on_chat(
        self, user: User, message: str
    ) -> None:

        if message.strip().lower() == "/coordena":

            if user.id != OWNER_ID:
                return

            try:
                room_users = await self.highrise.get_room_users()

                for player, position in room_users.content:

                    if player.id != user.id:
                        continue

                    if isinstance(position, Position):
                        await self.highrise.send_whisper(
                            user.id,
                            f"📍 Suas coordenadas:\n"
                            f"X: {position.x}\n"
                            f"Y: {position.y}\n"
                            f"Z: {position.z}\n"
                            f"Direção: {position.facing}"
                        )
                    else:
                        await self.highrise.send_whisper(
                            user.id,
                            "Fique em pé para obter as coordenadas."
                        )

                    return

                await self.highrise.send_whisper(
                    user.id,
                    "Posição não encontrada."
                )

            except Exception as e:
                print(f"[COORDENA] Erro: {e}")

    async def on_whisper(
        self, user: User, message: str
    ) -> None:
        pass

    async def on_user_join(
        self, user: User, pos: Position
    ) -> None:
        pass

    async def on_user_leave(
        self, user: User
    ) -> None:
        pass

    async def on_user_move(
        self, user: User,
        destination: Position | AnchorPosition
    ) -> None:
        pass

    async def run(self, room_id, token):
        definitions = [
            BotDefinition(self, room_id, token)
        ]
        await __main__.main(definitions)


if __name__ == "__main__":
    room_id = authorization.room
    token = authorization.token
    arun(Bot().run(room_id, token))
