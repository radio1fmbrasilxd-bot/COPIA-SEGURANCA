import os


class config:
    ownerName = "XD_yago"

    interaction_distance = 6.0
    approach_delay = 5
    greeting_cooldown = 300

    memory_duration = 10800
    history_limit = 6
    summary_max_words = 50
    response_max_words = 25

    max_active_conversations = 1

    ai_providers = [
        "gemini",
        "groq",
        "openrouter"
    ]


class authorization:
    room = os.environ.get("HIG HRISE_ROOM_ID".replace(" ", ""))
    token = os.environ.get("HIGHRISE_BOT_TOKEN")
