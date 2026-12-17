import importlib.util
import os
import json
import time
from highrise import User


def get_user_permissions(user: User):
    with open("config/permissions.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    for permission in data["permissions"]:
        if permission["username"] == user.username:
            return permission["permissions"]

    return []


class CommandHandler:
    def __init__(self, bot):
        self.bot = bot
        self.commands = {}
        self.cooldowns = {}
        self.load_commands()

    def load_commands(self):
        commands_dir = os.path.join(
            os.path.dirname(__file__), "..", "commands"
        )

        for category in os.listdir(commands_dir):
            category_dir = os.path.join(commands_dir, category)

            if os.path.isdir(category_dir):
                for command_file in os.listdir(category_dir):
                    if command_file.endswith(".py"):
                        command_name = os.path.splitext(command_file)[0]
                        command_module = f"src.commands.{category}.{command_name}"

                        spec = importlib.util.spec_from_file_location(
                            command_module,
                            os.path.join(category_dir, command_file)
                        )

                        module = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(module)

                        command = getattr(module, "Command")(self.bot)
                        self.commands[command.name] = command

                        if hasattr(command, "aliases"):
                            for alias in command.aliases:
                                self.commands[alias] = command

    async def handle_command(self, user, message):
        parts = message.strip().split()

        if not parts:
            return

        command = self.commands.get("emote")

        if not command:
            return

        user_permissions = get_user_permissions(user)

        if hasattr(command, "permissions"):
            if not all(p in user_permissions for p in command.permissions):
                await self.bot.highrise.send_whisper(
                    user.id,
                    "You don't have permissions to use this command."
                )
                return

        if message.strip().lower() != "stop":
            cooldown = command.cooldown
            user_id = user.id

            if "emote" in self.cooldowns and user_id in self.cooldowns["emote"]:
                remaining_time = self.cooldowns["emote"][user_id] - time.time()

                if remaining_time > 0:
                    await self.bot.highrise.send_whisper(
                        user_id,
                        f"emote is on cooldown. Try again in {int(remaining_time)} seconds."
                    )
                    return

            if "emote" not in self.cooldowns:
                self.cooldowns["emote"] = {}

            self.cooldowns["emote"][user_id] = time.time() + cooldown

        await command.execute(user, parts, message)
