import asyncio
import re
import unicodedata
import yt_dlp


def normalize(text):
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(
        char for char in text
        if not unicodedata.combining(char)
    )
    return re.sub(r"[^a-z0-9\s]", " ", text)


def score_music(info, query):
    title = normalize(info.get("title") or "")
    artist = normalize(info.get("artist") or "")
    uploader = normalize(info.get("uploader") or "")
    query = normalize(query)

    words = set(query.split())
    title_words = set(title.split())
    artist_words = set((artist + " " + uploader).split())

    score = 0

    for word in words:
        if word in title_words:
            score += 10

        if word in artist_words:
            score += 8

    unwanted = [
        "remix",
        "cover",
        "sped up",
        "slowed",
        "nightcore",
        "karaoke",
        "instrumental",
        "reverb",
        "mashup",
        "bootleg",
        "edit",
        "8d",
        "live"
    ]

    for term in unwanted:
        pattern = r"\b" + re.escape(term) + r"\b"

        if re.search(pattern, title):
            if not re.search(pattern, query):
                score -= 40

    if "official" in title:
        score += 10

    if "original" in title:
        score += 10

    return score


def find_audio(query):
    query = query.strip()

    if not query:
        raise ValueError("Informe uma música.")

    is_link = query.startswith(("https://", "http://"))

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
        search = query if is_link else f"scsearch5:{query}"

        info = ydl.extract_info(
            search,
            download=False
        )

        if not info:
            raise ValueError("Música não encontrada.")

        if "entries" in info:
            entries = [
                item for item in info["entries"]
                if item is not None
                and item.get("url")
                and 0 < (item.get("duration") or 0) <= 480
            ]

            if not entries:
                raise ValueError("Música não encontrada.")

            entries.sort(
                key=lambda item: score_music(item, query),
                reverse=True
            )

            for item in entries:
                print(
                    f"[RADIO] Opção: {item.get('title')} | "
                    f"Artista: {item.get('uploader')} | "
                    f"Pontos: {score_music(item, query)}",
                    flush=True
                )

            info = entries[0]

        audio_url = info.get("url")

        if not audio_url:
            raise ValueError("Áudio indisponível.")

        print(
            f"[RADIO] Música selecionada: "
            f"{info.get('title', 'Desconhecida')} | "
            f"Artista: {info.get('uploader', 'Desconhecido')} | "
            f"Duração: {info.get('duration')}s",
            flush=True
        )

        return audio_url


async def get_audio_source(query):
    return await asyncio.to_thread(
        find_audio,
        query
    )
