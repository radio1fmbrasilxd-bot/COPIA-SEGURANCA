from highrise.models import User
from config.config import loggers


async def on_join(bot, user: User) -> None:
    if loggers.joins:
        print(f"User joined: {user.username}:{user.id}")
    await bot.highrise.chat(f"{user.username} <b>✨<#FFD700>━━━━━━━━━━━━━━━━━━<#FFD700> ✨

💜 <#DDA0DD> BEM-VINDO(A) AO CAFÉ PÚBLICO! <#DDA0DD> 💜

☕ <#FFFFFF>A casa é sua! Fique à vontade e aproveite!

🕺 <#00FFFF> Use os emotes digitando um número de <#FFFF00>1 a 282 <#FFFF00> ou o <#00FF00>nome do emote <#00FF00> no chat!

🛑 <#FF5555> Digite STOP para parar seu emote.

💜 <#FFD700>Divirta-se e aproveite o café! <#FFD700>

✨ <#FFD700>━━━━━━━━━━━━━━━━━━✨")
