import asyncio
from highrise.models import SessionMetadata, Position
from config.config import config, loggers
from src.radio_player import radio_player


async def on_start(bot, session_metadata: SessionMetadata) -> None:
    if loggers.SessionMetadata:
        rate_limits = session_metadata.rate_limits
        formatted_rate_limits = ', '.join(
            str(value) for value in rate_limits.values()
        )

        print(
            f"Bot ID: {session_metadata.user_id}\n"
            f"Rate Limits: {formatted_rate_limits}\n"
            f"Connection ID: {session_metadata.connection_id}\n"
            f"SDK Version: {session_metadata.sdk_version}"
        )

    coords = config.coordinates

    await bot.highrise.walk_to(
        Position(
            coords['x'],
            coords['y'],
            coords['z'],
            coords['facing']
        )
    )

    radio_task = getattr(bot, "radio_task", None)

    if radio_task is None or radio_task.done():
        bot.radio_task = asyncio.create_task(
            radio_player(bot)
        )

        print(
            "[RADIO] Reprodução automática ativada!",
            flush=True
        )

    print(f"{config.botName} is now ready.")
