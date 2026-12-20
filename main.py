
print("[DEBUG] Iniciando main.py...", flush=True)

import logging
import traceback

from asyncio import run as arun
from highrise import BaseBot
from highrise import __main__
from highrise.__main__ import BotDefinition
from highrise.models import (
    AnchorPosition,
    Position,
    SessionMetadata,
    User
)
from config.config import authorization, config


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)

print("[DEBUG] Bibliotecas carregadas.", flush=True)


OWNER_ID = "634dc0002878f7dc55944959"


class Bot(BaseBot):
    def __init__(self):
        super().__init__()
        print("[DEBUG] Bot inicializado.", flush=True)

    async def on_start(
        self, session_metadata: SessionMetadata
    ) -> None:
        print("[HIGHRISE] Lyra_XD conectada!", flush=True)
        print(f"Bot ID: {session_metadata.user_id}", flush=True)
        print(f"Conexão ID: {session_metadata.connection_id}", flush=True)
        print(f"Rate Limits: {session_metadata.rate_limits}", flush=True)

        coords = config.coordinates

        try:
            print("[POSICAO] Teletransportando Lyra...", flush=True)

            await self.highrise.teleport(
                session_metadata.user_id,
                Position(
                    coords["x"],
                    coords["y"],
                    coords["z"],
                    coords["facing"]
                )
            )

            print("[POSICAO] Lyra teletransportada!", flush=True)

        except Exception as e:
            print(f"[POSICAO] Erro: {e}", flush=True)
    async def on_chat(
        self, user: User, message: str
    ) -> None:

        print(f"[CHAT] {user.username}: {message}", flush=True)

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
                print(f"[COORDENA] Erro: {e}", flush=True)

    async def on_whisper(
        self, user: User, message: str
    ) -> None:
        pass

    async def on_user_join(
        self, user: User, pos: Position
    ) -> None:
        print(f"[ENTROU] {user.username}", flush=True)

    async def on_user_leave(
        self, user: User
    ) -> None:
        print(f"[SAIU] {user.username}", flush=True)

    async def on_user_move(
        self, user: User,
        destination: Position | AnchorPosition
    ) -> None:
        pass

    async def run(self, room_id, token):

        print("[DEBUG] Criando BotDefinition...", flush=True)

        definitions = [
            BotDefinition(self, room_id, token)
        ]

        print("[DEBUG] Conectando ao Highrise...", flush=True)

        await __main__.main(definitions)

        print("[DEBUG] SDK encerrou a execução.", flush=True)


if __name__ == "__main__":

    room_id = authorization.room
    token = authorization.token

    print(f"[DEBUG] Sala: {room_id}", flush=True)
    print(f"[DEBUG] Chave carregada: {bool(token)}", flush=True)

    if not room_id or not token:
        raise RuntimeError("Credenciais ausentes.")

    try:
        arun(Bot().run(room_id, token))

    except Exception:
        print("[ERRO] Falha na execução do bot.", flush=True)
        traceback.print_exc()
        raise
