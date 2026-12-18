import asyncio
import yt_dlp


def find_audio(query):
    query = query.strip()

    if not query:
        raise ValueError("Informe uma música.")

    if not query.startswith(("https://", "http://")):
        query = f"scsearch1:{query}"

    options = {
        "format": "bestaudio/best",
        "quiet": True,
        "no_warnings": False,
        "noplaylist": True,
        "skip_download": True,
        "socket_timeout": 15,
        "retries": 1,
        "js_runtimes": {
            "node": {}
        }
    }

    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(
            query,
            download=False
        )

        if not info:
            raise ValueError("Música não encontrada.")

        if "entries" in info:
            entries = [
                item for item in info["entries"]
                if item is not None
            ]

            if not entries:
                raise ValueError("Música não encontrada.")

            info = entries[0]

        audio_url = info.get("url")

        if not audio_url:
            raise ValueError("Áudio indisponível.")

        print(
            f"[RADIO] Música encontrada: "
            f"{info.get('title', 'Desconhecida')}",
            flush=True
        )

        return audio_url


async def get_audio_source(query):
    return await asyncio.to_thread(
        find_audio,
        query
    )
