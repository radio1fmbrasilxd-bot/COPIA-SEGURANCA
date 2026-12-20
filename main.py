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


class Bot(BaseBot):
    def __init__(self):
        super().__init__()

    async def on_start(
        self, session_metadata: SessionMetadata
    ) -> None:
        print("Bot de IA conectado ao Highrise!")

    async def on_chat(
        self, user: User, message: str
    ) -> None:
        pass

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
