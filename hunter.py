import asyncio
import math
import random

from highrise.models import Position


class Hunter:

    def __init__(self, bot):
        self.bot = bot
        self.positions = {}
        self.names = {}
        self.task = None
        self.target_id = None
        self.capture_distance = 2.0

    def update(self, user, position):
        self.positions[user.id] = position
        self.names[user.id] = user.username

    async def sync(self):
        response = await self.bot.highrise.get_room_users()

        self.positions = {
            user.id: position
            for user, position in response.content
        }

        self.names = {
            user.id: user.username
            for user, position in response.content
        }

    async def start(self, user_id=None):

        await self.stop()

        self.task = asyncio.create_task(
            self.chase()
        )

    async def stop(self):

        self.target_id = None

        if self.task and not self.task.done():
            self.task.cancel()

            try:
                await self.task
            except asyncio.CancelledError:
                pass

        self.task = None

    async def chase(self):

        captured = set()

        try:

            await asyncio.sleep(5)

            clock = asyncio.get_running_loop()
            next_sync = 0
            last_send = 0
            last_destination = None

            while True:

                now = clock.time()

                if now >= next_sync:
                    await self.sync()
                    next_sync = clock.time() + 2

                candidates = [
                    user_id
                    for user_id, position in self.positions.items()
                    if user_id != self.bot.bot_id
                    and user_id not in captured
                    and isinstance(position, Position)
                ]

                if not candidates:
                    self.target_id = None
                    await asyncio.sleep(1)
                    continue

                if self.target_id not in candidates:

                    self.target_id = random.choice(candidates)
                    last_destination = None
                    last_send = 0

                target = self.positions[self.target_id]

                hunter = self.positions.get(
                    self.bot.bot_id
                )

                if isinstance(hunter, Position):

                    distance = math.dist(
                        (hunter.x, hunter.y, hunter.z),
                        (target.x, target.y, target.z)
                    )

                    if distance <= self.capture_distance:

                        name = self.names.get(
                            self.target_id, "Jogador"
                        )

                        captured.add(self.target_id)

                        await self.bot.highrise.chat(
                            f"👹 PEGUEI @{name}!"
                        )

                        self.target_id = None

                        await asyncio.sleep(1)
                        continue

                destination = (
                    target.x,
                    target.y,
                    target.z
                )

                if (
                    destination != last_destination
                    or now - last_send >= 2
                ):

                    await self.bot.highrise.walk_to(target)

                    last_destination = destination
                    last_send = now

                await asyncio.sleep(0.5)

        except asyncio.CancelledError:
            raise

        except Exception as e:
            print(f"[CACADOR] Erro: {e}", flush=True)

        finally:
            self.target_id = None
