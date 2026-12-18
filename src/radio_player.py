import asyncio
from src.radio import play_music
from src.audio import get_audio_source


async def radio_player(bot):
    while True:
        queue = getattr(bot, "radio_queue", [])

        if not queue:
            await asyncio.sleep(2)
            continue

        music = queue.pop(0)
        bot.radio_current = music

        try:
            audio_query = music.get(
                "audio_query",
                music["song"]
            )

            print(
                f"[RADIO] Pesquisando: {audio_query}",
                flush=True
            )

            audio_source = await get_audio_source(
                audio_query
            )

            if not audio_source:
                raise ValueError("Áudio indisponível.")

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
                raise ValueError("Falha na reprodução.")

        except asyncio.CancelledError:
            raise

        except Exception as e:
            print(
                f"[RADIO] Erro: {e}",
                flush=True
            )

            try:
                await bot.highrise.send_whisper(
                    music["user_id"],
                    "❌ Não foi possível reproduzir sua música."
                )
            except Exception:
                pass

        finally:
            bot.radio_current = None

        await asyncio.sleep(1)
