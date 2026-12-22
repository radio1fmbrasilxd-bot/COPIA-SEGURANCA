import os
import json
import urllib.request
import urllib.error


def request_json(url, headers=None, data=None):

    request = urllib.request.Request(
        url,
        headers=headers or {},
        data=(
            json.dumps(data).encode("utf-8")
            if data is not None else None
        ),
        method="POST" if data is not None else "GET"
    )

    with urllib.request.urlopen(
        request,
        timeout=60
    ) as response:

        return json.loads(
            response.read().decode("utf-8")
        )


def list_google_models():

    key = os.environ.get("GEMINI_API_KEY")

    if not key:
        raise RuntimeError("GEMINI_API_KEY ausente")

    url = (
        "https://generativelanguage.googleapis.com"
        "/v1beta/models?pageSize=100"
    )

    models = []

    while url:

        result = request_json(
            url,
            headers={"x-goog-api-key": key}
        )

        for model in result.get("models", []):

            name = model.get("name", "")

            if "generateContent" in model.get(
                "supportedGenerationMethods", []
            ):
                models.append(name)

        token = result.get("nextPageToken")

        if token:
            from urllib.parse import urlencode

            url = (
                "https://generativelanguage.googleapis.com"
                "/v1beta/models?"
                + urlencode({
                    "pageSize": 100,
                    "pageToken": token
                })
            )
        else:
            url = None

    return models


def ask_groq(messages):

    raise RuntimeError(
        "Groq temporariamente desativado"
    )


if __name__ == "__main__":

    try:
        print("Consultando modelos Google...")

        for model in list_google_models():
            print(model)

    except Exception as e:
        print(f"Erro Google: {e}", flush=True)

def ask_google(model, messages):

    key = os.environ.get("GEMINI_API_KEY")

    if not key:
        raise RuntimeError("GEMINI_API_KEY ausente")

    url = (
        "https://generativelanguage.googleapis.com"
        f"/v1beta/models/{model}:generateContent"
    )

    contents = []

    for message in messages:

        role = message["role"]

        contents.append({
            "role": (
                "model" if role == "assistant"
                else "user"
            ),
            "parts": [
                {"text": message["content"]}
            ]
        })

    data = {
        "contents": contents,
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 2048
        }
    }

    result = request_json(
        url,
        headers={
            "x-goog-api-key": key,
            "Content-Type": "application/json"
        },
        data=data
    )

    parts = result["candidates"][0]["content"]["parts"]

    answer = "".join(
        part.get("text", "")
        for part in parts
        if not part.get("thought", False)
    ).strip()

    if not answer:
        candidate = result["candidates"][0]

        print(
            f"Modelo: {model}\n"
            f"Motivo: {candidate.get('finishReason')}\n"
            f"Tokens: {result.get('usageMetadata')}",
            flush=True
        )

        raise RuntimeError("Resposta vazia do Google")

    return answer

def ask_cloudflare(model, messages):

    token = os.environ.get("CLOUDFLARE_API_TOKEN")
    account = os.environ.get("CLOUDFLARE_ACCOUNT_ID")

    if not token or not account:
        raise RuntimeError("Cloudflare nao configurada")

    url = (
        "https://api.cloudflare.com/client/v4"
        f"/accounts/{account}/ai/run/{model}"
    )

    data = {
        "messages": messages,
        "max_tokens": 512,
        "temperature": 0.7
    }

    result = request_json(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        },
        data=data
    )

    if not result.get("success"):
        raise RuntimeError(
            f"Erro Cloudflare: {result.get('errors')}"
        )

    answer = result.get("result", {}).get("response", "")

    if not isinstance(answer, str) or not answer.strip():
        raise RuntimeError("Resposta vazia da Cloudflare")

    return answer.strip()
