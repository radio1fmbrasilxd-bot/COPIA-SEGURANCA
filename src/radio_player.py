import asyncio
from src.radio import play_music


async def radio_player(bot):
    while True:
        queue = getattr(bot, "radio_queue", [])

        if not queue:
            await asyncio.sleep(2)
            continue

        music = queue.pop(0)
        bot.radio_current = music

        try:
            audio_source = music.get("audio_source")

            if not audio_source:
                print("[RADIO] Fonte de áudio indisponível.")
                continue

            await bot.highrise.chat(
                f"🎵 <#DDA0DD>TOCANDO AGORA\n"
                f"<#FFFFFF>{music['song'][:80]}\n"
                f"<#FFD700>Pedido: @{music['username']}"
            )

            success = await play_music(
                audio_source,
                music["duration"]
            )

            if not success:
                print("[RADIO] Falha na reprodução.")

        except asyncio.CancelledError:
            raise

        except Exception as e:
            print(f"[RADIO] Erro: {type(e).__name__}")

        finally:
            bot.radio_current = None

        await asyncio.sleep(1)
