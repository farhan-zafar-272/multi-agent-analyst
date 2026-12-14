"""Client for an OpenAI-compatible chat completions API."""

import logging

import requests

from app.config import settings

logger = logging.getLogger(__name__)


class LLMError(Exception):
    """Raised when the LLM call cannot be completed."""


def ask_llm(
    prompt: str,
    system: str = "You are a helpful assistant.",
    temperature: float = 0.2,
    max_completion_tokens: int = 3000,
) -> str:
    """Send one question to the LLM and return its text answer."""
    if not (settings.llm_api_key and settings.llm_base_url and settings.llm_model):
        raise LLMError("Set LLM_API_KEY, LLM_BASE_URL and LLM_MODEL in .env")

    url = f"{settings.llm_base_url.rstrip('/')}/chat/completions"
    payload = {
        "model": settings.llm_model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        "temperature": temperature,
        "max_completion_tokens": max_completion_tokens,
    }
    if settings.llm_reasoning_effort:
        payload["reasoning_effort"] = settings.llm_reasoning_effort
    headers = {"Authorization": f"Bearer {settings.llm_api_key}"}

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
    except requests.RequestException as error:
        raise LLMError(f"Could not reach the LLM service: {error}") from error

    if response.status_code != 200:
        raise LLMError(
            f"LLM service returned status {response.status_code}: "
            f"{response.text[:200]}"
        )

    data = response.json()
    logger.info("LLM usage: %s", data.get("usage", {}))

    choice = data["choices"][0]
    answer = choice["message"].get("content")
    if not answer:
        raise LLMError(
            f"The model returned an empty answer "
            f"(finish_reason={choice.get('finish_reason')}). "
            "Try a larger max_completion_tokens."
        )
    return answer