import os
import json
import re
import time
import asyncio
import urllib.request
import urllib.parse


API_KEY = os.environ.get("YOUTUBE_API_KEY")
BASE_URL = "https://www.googleapis.com/youtube/v3"

MAX_DURATION = 480
CACHE_TTL = 86400
CACHE_LIMIT = 500

search_cache = {}


def api_request(endpoint, params):
    if not API_KEY:
        raise ValueError("API do YouTube não configurada.")

    params["key"] = API_KEY

    url = (
        f"{BASE_URL}/{endpoint}?"
        + urllib.parse.urlencode(params)
    )

    with urllib.request.urlopen(url, timeout=15) as response:
        return json.loads(response.read().decode("utf-8"))


def duration_seconds(duration):
    match = re.fullmatch(
        r"P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?",
        duration
    )

    if not match:
        raise ValueError("Duração desconhecida.")

    days, hours, minutes, seconds = [
        int(value or 0) for value in match.groups()
    ]

    return days * 86400 + hours * 3600 + minutes * 60 + seconds


def find_music(query):
    query = query.strip()
    cache_key = query.casefold()

    cached = search_cache.get(cache_key)

    if cached:
        saved_time, result = cached

        if time.time() - saved_time < CACHE_TTL:
            return result.copy()

    parsed = urllib.parse.urlparse(query)
    video_id = None

    if parsed.scheme in ("http", "https"):
        host = parsed.hostname or ""
        params = urllib.parse.parse_qs(parsed.query)

        if "list" in params:
            raise ValueError("Playlists não são permitidas.")

        if host == "youtu.be":
            video_id = parsed.path.strip("/")

        elif host in (
            "youtube.com",
            "www.youtube.com",
            "m.youtube.com",
            "music.youtube.com"
        ):
            if parsed.path == "/watch":
                video_id = params.get("v", [None])[0]

            elif parsed.path.startswith("/shorts/"):
                video_id = parsed.path.split("/")[2]

        if not video_id:
            raise ValueError("Link do YouTube inválido.")

    else:
        data = api_request("search", {
            "part": "snippet",
            "q": query,
            "type": "video",
            "maxResults": 1,
            "videoCategoryId": "10"
        })

        items = data.get("items", [])

        if not items:
            raise ValueError("Música não encontrada.")

        video_id = items[0]["id"]["videoId"]

    data = api_request("videos", {
        "part": "snippet,contentDetails",
        "id": video_id
    })

    items = data.get("items", [])

    if not items:
        raise ValueError("Vídeo não encontrado.")

    video = items[0]
    snippet = video["snippet"]

    if snippet.get("liveBroadcastContent") != "none":
        raise ValueError("Transmissões ao vivo não são permitidas.")

    duration = duration_seconds(
        video["contentDetails"]["duration"]
    )

    if duration <= 0:
        raise ValueError("Duração inválida.")

    if duration > MAX_DURATION:
        raise ValueError("A música ultrapassa 8 minutos.")

    result = {
        "id": video_id,
        "title": snippet["title"],
        "duration": duration,
        "url": f"https://www.youtube.com/watch?v={video_id}"
    }

    if len(search_cache) >= CACHE_LIMIT:
        search_cache.pop(next(iter(search_cache)))

    search_cache[cache_key] = (time.time(), result)

    return result.copy()


async def search_music(query):
    return await asyncio.to_thread(find_music, query)
