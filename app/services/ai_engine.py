"""
ai_engine.py — Handles all Groq API calls for documentation generation.
Uses llama-3.3-70b-versatile via the OpenAI-compatible endpoint.

Rate limit handling:
  - Free tier: 12,000 TPM (tokens per minute)
  - Auto-retry with exponential backoff on 429 errors
  - Mandatory pause between calls to stay under TPM limit
"""

import json
import os
import re
import time
import requests
from dotenv import load_dotenv

from app.utils.prompts import (
    project_overview_prompt,
    tech_stack_prompt,
    folder_structure_prompt,
    api_docs_prompt,
    architecture_prompt,
    setup_instructions_prompt,
    improvements_prompt,
    readme_prompt,
)

load_dotenv()

GROQ_API_URL      = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL        = "llama-3.3-70b-versatile"
GROQ_API_KEY      = os.getenv("GROQ_API_KEY", "")

REQUEST_TIMEOUT   = 90        # seconds per request
INTER_CALL_DELAY  = 8         # seconds to wait BEFORE every AI call (free tier TPM safety)
MAX_RETRIES       = 5         # max retries on 429
RETRY_BASE_DELAY  = 15        # seconds for first retry (doubles each attempt)


def _call_groq(prompt: str, max_tokens: int = 800, temperature: float = 0.3) -> str:
    """
    POST to Groq chat completions with automatic retry on rate-limit (429).
    Waits INTER_CALL_DELAY seconds before every call to spread TPM usage
    across the free tier's 12,000 token-per-minute window.
    """
    if not GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY is not set. Add it to your .env file.")

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": GROQ_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": temperature,
    }

    # Mandatory inter-call pause — keeps TPM within free-tier limits
    time.sleep(INTER_CALL_DELAY)

    for attempt in range(MAX_RETRIES):
        try:
            response = requests.post(
                GROQ_API_URL, json=payload, headers=headers, timeout=REQUEST_TIMEOUT
            )
        except requests.exceptions.Timeout:
            raise RuntimeError("Groq API request timed out. Try again.")
        except requests.exceptions.ConnectionError:
            raise RuntimeError("Could not connect to Groq API. Check your internet connection.")

        if response.status_code == 200:
            return response.json()["choices"][0]["message"]["content"].strip()

        if response.status_code == 429:
            wait = RETRY_BASE_DELAY * (2 ** attempt)
            try:
                msg = response.json().get("error", {}).get("message", "")
                # Groq error body often says "Please try again in 2.5s" or "in 1m30s"
                m = re.search(r"try again in (\d+(?:\.\d+)?)(m?)s", msg)
                if m:
                    secs = float(m.group(1))
                    if m.group(2) == "m":
                        secs *= 60
                    wait = max(secs + 3, wait)  # add 3s safety buffer
            except Exception:
                pass

            if attempt < MAX_RETRIES - 1:
                time.sleep(wait)
                continue
            else:
                raise RuntimeError(
                    f"Groq rate limit hit after {MAX_RETRIES} retries. "
                    "Wait ~1 minute then click Analyze again, or upgrade to Groq Dev tier."
                )

        raise RuntimeError(f"Groq API error {response.status_code}: {response.text[:400]}")


def _parse_json_response(raw: str, fallback: object) -> object:
    """
    Try to parse JSON from the model response.
    Strips markdown code fences if present.
    Returns fallback on failure.
    """
    # Strip ```json ... ``` or ``` ... ``` fences
    cleaned = re.sub(r"```(?:json)?\s*", "", raw).strip().rstrip("`").strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Try to find the first [...] or {...} block
        for pattern in (r"\[.*\]", r"\{.*\}"):
            m = re.search(pattern, cleaned, re.DOTALL)
            if m:
                try:
                    return json.loads(m.group())
                except json.JSONDecodeError:
                    pass
    return fallback


# ─── Individual AI calls (max_tokens reduced to stay within free-tier TPM) ────


def ai_project_overview(tree_string: str, sample_code: str) -> str:
    prompt = project_overview_prompt(tree_string, sample_code[:3000])
    return _call_groq(prompt, max_tokens=400)


def ai_tech_stack(imports: list[str], extensions: list[str], sample_code: str) -> list[str]:
    prompt = tech_stack_prompt(imports, extensions, sample_code[:1500])
    raw    = _call_groq(prompt, max_tokens=200)
    result = _parse_json_response(raw, [])
    return result if isinstance(result, list) else [raw]


def ai_folder_structure(tree_string: str) -> list[dict]:
    prompt = folder_structure_prompt(tree_string)
    raw    = _call_groq(prompt, max_tokens=600)
    result = _parse_json_response(raw, [])
    return result if isinstance(result, list) else []


def ai_api_docs(routes: list[dict], sample_code: str) -> list[dict]:
    if not routes:
        return []
    prompt = api_docs_prompt(routes, sample_code[:2000])
    raw    = _call_groq(prompt, max_tokens=800)
    result = _parse_json_response(raw, [])
    return result if isinstance(result, list) else []


def ai_architecture(tree_string: str, sample_code: str, tech_stack: list[str]) -> str:
    prompt = architecture_prompt(tree_string, sample_code[:2500], ", ".join(tech_stack))
    return _call_groq(prompt, max_tokens=600)


def ai_setup_instructions(tech_stack: list[str], tree_string: str) -> list[str]:
    prompt = setup_instructions_prompt(", ".join(tech_stack), tree_string)
    raw    = _call_groq(prompt, max_tokens=400)
    result = _parse_json_response(raw, [])
    return result if isinstance(result, list) else [raw]


def ai_improvements(sample_code: str, tech_stack: list[str], api_count: int) -> list[str]:
    prompt = improvements_prompt(sample_code[:2000], ", ".join(tech_stack), api_count)
    raw    = _call_groq(prompt, max_tokens=400)
    result = _parse_json_response(raw, [])
    return result if isinstance(result, list) else [raw]


def ai_readme(doc: dict) -> str:
    prompt = readme_prompt(doc)
    return _call_groq(prompt, max_tokens=1500, temperature=0.4)


# ─── Master orchestrator ─────────────────────────────────────────────────────


def generate_full_documentation(scan: dict) -> dict:
    """
    Run all 8 AI generation steps with pacing between calls.
    Each call waits INTER_CALL_DELAY seconds before executing,
    and auto-retries on 429 rate-limit errors with exponential backoff.
    Total expected time on free tier: ~2-3 minutes.
    """
    tree_string = scan["tree_string"]
    sample_code = scan["sample_code"]
    imports = scan["all_imports"]
    routes = scan["all_routes"]
    extensions = scan["extensions"]

    # Step 1 — Overview
    overview = ai_project_overview(tree_string, sample_code)

    # Step 2 — Tech stack
    tech_stack = ai_tech_stack(imports, extensions, sample_code)

    # Step 3 — Folder structure explanation
    folder_structure = ai_folder_structure(tree_string)

    # Step 4 — API docs
    api_docs = ai_api_docs(routes, sample_code)

    # Step 5 — Architecture
    architecture = ai_architecture(tree_string, sample_code, tech_stack)

    # Step 6 — Setup instructions
    setup_instructions = ai_setup_instructions(tech_stack, tree_string)

    # Step 7 — Improvements
    improvements = ai_improvements(sample_code, tech_stack, len(routes))

    # Assemble intermediate doc
    doc = {
        "project_overview": overview,
        "tech_stack": tech_stack,
        "folder_structure": folder_structure,
        "api_docs": api_docs,
        "architecture": architecture,
        "setup_instructions": setup_instructions,
        "improvements": improvements,
        "markdown_output": "",  # filled next
    }

    # Step 8 — README markdown
    doc["markdown_output"] = ai_readme(doc)

    return doc