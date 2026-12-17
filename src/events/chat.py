
from highrise.models import User
from config.config import loggers
import json


async def on_chat(bot, user: User, message: str) -> None:
    if loggers.messages:
        print(f"{user.username}: {message}")

    command = message.strip().lower()

    if command == "stop":
        await bot.command_handler.handle_command(user, command)
        return

    try:
        with open("config/json/emotes.json", "r", encoding="utf-8") as f:
            emotes = json.load(f)

        if any(
            emote["name"].lower() == command
            for emote in emotes
        ) or (command.isdigit() and 1 <= int(command) <= len(emotes)):
            await bot.command_handler.handle_command(user, command)

    except (FileNotFoundError, json.JSONDecodeError, KeyError, TypeError) as e:
        print(f"Error loading emotes: {e}")
