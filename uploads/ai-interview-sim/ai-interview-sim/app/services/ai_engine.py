"""
services/ai_engine.py
Central Groq API client — all LLM calls go through this module.
"""

import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL   = "llama-3.3-70b-versatile"


def _get_api_key() -> str:
    key = os.getenv("GROQ_API_KEY", "")
    if not key:
        raise EnvironmentError(
            "GROQ_API_KEY is not set. Add it to your .env file."
        )
    return key


def call_groq(
    system_prompt: str,
    user_message: str,
    max_tokens: int = 2048,
    temperature: float = 0.7,
) -> str:
    """
    Send a chat completion request to Groq and return the raw text response.
    Raises RuntimeError on HTTP / parse failures.
    """
    headers = {
        "Authorization": f"Bearer {_get_api_key()}",
        "Content-Type":  "application/json",
    }

    payload = {
        "model":       GROQ_MODEL,
        "max_tokens":  max_tokens,
        "temperature": temperature,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_message},
        ],
    }

    try:
        response = requests.post(
            GROQ_API_URL,
            headers=headers,
            json=payload,
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()

    except requests.exceptions.Timeout:
        raise RuntimeError("Groq API request timed out after 60 s.")
    except requests.exceptions.HTTPError as exc:
        detail = ""
        try:
            detail = exc.response.json().get("error", {}).get("message", "")
        except Exception:
            pass
        raise RuntimeError(f"Groq API HTTP error {exc.response.status_code}: {detail}") from exc
    except Exception as exc:
        raise RuntimeError(f"Unexpected error calling Groq API: {exc}") from exc


def call_groq_json(
    system_prompt: str,
    user_message: str,
    max_tokens: int = 2048,
) -> dict | list:
    """
    Call Groq and parse the response as JSON.
    Strips common markdown fences before parsing.
    """
    raw = call_groq(system_prompt, user_message, max_tokens=max_tokens, temperature=0.3)

    # Strip optional markdown code fences
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        cleaned = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            f"LLM returned non-JSON content: {cleaned[:300]}"
        ) from exc
