import os
import asyncio
from urllib.parse import quote


radio_lock = asyncio.Lock()


def get_zeno_url():
    host = os.environ["ZENO_HOST"]
    port = os.environ["ZENO_PORT"]
    mount = os.environ["ZENO_MOUNT"].lstrip("/")
    username = quote(os.environ["ZENO_USERNAME"], safe="")
    password = quote(os.environ["ZENO_PASSWORD"], safe="")

    return (
        f"icecast://{username}:{password}"
        f"@{host}:{port}/{mount}"
    )


async def transmit_audio(input_args, duration):
    async with radio_lock:
        process = None

        try:
            print("[RADIO] Iniciando transmissão...", flush=True)

            process = await asyncio.create_subprocess_exec(
                "ffmpeg",
                "-hide_banner",
                "-loglevel", "error",
                "-nostdin",
                "-re",
                *input_args,
                "-vn",
                "-t", str(duration),
                "-ac", "2",
                "-ar", "44100",
                "-c:a", "libmp3lame",
                "-b:a", "128k",
                "-content_type", "audio/mpeg",
                "-f", "mp3",
                get_zeno_url(),
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL
            )

            await asyncio.wait_for(
                process.wait(),
                timeout=duration + 30
            )

            if process.returncode == 0:
                print(
                    "[RADIO] Reprodução concluída!",
                    flush=True
                )
                return True

            print(
                f"[RADIO] Falha: código {process.returncode}",
                flush=True
            )
            return False

        except asyncio.CancelledError:
            raise

        except Exception as e:
            print(
                f"[RADIO] Erro: {type(e).__name__}",
                flush=True
            )
            return False

        finally:
            if process is not None and process.returncode is None:
                process.kill()
                await process.wait()

            print(
                "[RADIO] Transmissão encerrada.",
                flush=True
            )


async def play_music(audio_source, duration):
    if not audio_source:
        return False

    if not 0 < duration <= 480:
        print("[RADIO] Duração inválida.", flush=True)
        return False

    return await transmit_audio(
        ["-i", audio_source],
        duration
    )


async def test_radio():
    return await transmit_audio(
        [
            "-f", "lavfi",
            "-i",
            "sine=frequency=440:sample_rate=44100",
            "-af", "volume=0.3"
        ],
        10
    )
