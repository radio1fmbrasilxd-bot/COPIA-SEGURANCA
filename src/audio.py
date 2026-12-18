import asyncio
import yt_dlp


def find_audio(url):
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
            url,
            download=False
        )

        audio_url = info.get("url")

        if not audio_url:
            raise ValueError("Áudio indisponível.")

        return audio_url


async def get_audio_source(url):
    return await asyncio.to_thread(
        find_audio,
        url
    )
