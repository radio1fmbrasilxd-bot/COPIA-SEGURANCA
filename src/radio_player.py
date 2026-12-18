import asyncio
from src.radio import play_music
from src.audio import get_audio_source


async def prepare_music(music):
    audio_query = music.get(
        "audio_query",
        music["song"]
    )

    print(
        f"[RADIO] Preparando: {audio_query}",
        flush=True
    )

    audio_source = await get_audio_source(
        audio_query
    )

    if not audio_source:
        raise ValueError("Áudio indisponível.")

    print(
        f"[RADIO] Áudio preparado: {music['song']}",
        flush=True
    )

    return audio_source


async def radio_player(bot):
    prepared_music = None
    prepared_task = None

    try:
        while True:
            queue = getattr(bot, "radio_queue", [])

            if not queue:
                await asyncio.sleep(1)
                continue

            music = queue.pop(0)
            bot.radio_current = music
            playback_task = None

            try:
                if prepared_music is music and prepared_task:
                    task = prepared_task
                    prepared_task = None
                    prepared_music = None

                    try:
                        audio_source = await task
                    except Exception:
                        audio_source = await prepare_music(music)

                else:
                    if prepared_task:
                        prepared_task.cancel()

                        await asyncio.gather(
                            prepared_task,
                            return_exceptions=True
                        )

                    prepared_task = None
                    prepared_music = None

                    audio_source = await prepare_music(music)

                await bot.highrise.chat(
                    f"🎵 <#DDA0DD>TOCANDO AGORA\n"
                    f"<#FFFFFF>{music['song'][:80]}\n"
                    f"<#FFD700>Pedido: @{music['username']}"
                )

                playback_task = asyncio.create_task(
                    play_music(
                        audio_source,
                        music["duration"]
                    )
                )

                while not playback_task.done():
                    if queue and prepared_task is None:
                        prepared_music = queue[0]

                        prepared_task = asyncio.create_task(
                            prepare_music(prepared_music)
                        )

                    await asyncio.wait(
                        [playback_task],
                        timeout=1
                    )

                success = await playback_task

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
                if playback_task and not playback_task.done():
                    playback_task.cancel()

                    await asyncio.gather(
                        playback_task,
                        return_exceptions=True
                    )

                bot.radio_current = None

    finally:
        if prepared_task:
            prepared_task.cancel()

            await asyncio.gather(
                prepared_task,
                return_exceptions=True
            )
