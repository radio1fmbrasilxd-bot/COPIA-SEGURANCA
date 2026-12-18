from highrise.models import User
from config.config import loggers


async def on_leave(bot, user: User) -> None:
    if loggers.leave:
        print(f"User Left: {user.username}:{user.id}")

    if getattr(bot, "follow_user_id", None) == user.id:
        bot.follow_user_id = None
        bot.last_follow_move = 0

        print(
            f"[FOLLOW] Parei de seguir {user.username}.",
            flush=True
        )

    await bot.highrise.chat(f"{user.username} Left the room!")
