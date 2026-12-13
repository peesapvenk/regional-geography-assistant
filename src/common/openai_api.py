import os
from http import HTTPStatus

import httpx

EMBEDDING_MODEL = "text-embedding-3-small"


def request_openai(endpoint, payload):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise SystemExit("Set OPENAI_API_KEY in .env and run with `--env-file .env`.")

    try:
        response = httpx.post(
            f"https://api.openai.com/v1/{endpoint}",
            headers={"Authorization": f"Bearer {api_key}"},
            json=payload,
            timeout=30,
        )
        if response.status_code == HTTPStatus.UNAUTHORIZED:
            raise SystemExit(
                "OpenAI rejected the API key. Check or replace OPENAI_API_KEY in .env, "
                "then restart the app or rerun the command."
            )
        response.raise_for_status()
    except httpx.HTTPError as error:
        raise SystemExit(f"The OpenAI {endpoint} request failed. {error}") from None
    return response.json()


def request_embeddings(texts, model=EMBEDDING_MODEL):
    response = request_openai("embeddings", {"model": model, "input": texts})
    results = response["data"]
    if len(results) != len(texts):
        raise SystemExit("OpenAI returned a different number of embeddings than requested.")
    return results
