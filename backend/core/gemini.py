"""
core/gemini.py — Gemini client wrapper (google-genai SDK)

Centralises all Gemini access for the AI endpoints (Ask-a-CA, advisory,
tax planning, invoice comparison, and vision-based invoice extraction).

Mirrors the behaviour of the earlier Node/Express AI server it replaced:
  - Lazily constructs one client per API key. Several keys can be listed in
    GEMINI_API_KEYS; when one runs out of quota the next is used.
  - `has_key()` reports whether a usable key is configured (so /api/health
    and each route can decide between "gemini" and "fallback" mode).
  - `generate_text()` / `generate_json()` wrap generate_content with a small
    retry on transient 429/503 spikes.
  - `generate_json_from_image()` handles the vision (OCR) path.

Every caller is expected to wrap these in try/except and fall back to the
offline responses — Gemini is an enhancement, never a hard dependency.
"""
from __future__ import annotations

import json
import logging
import os
import re
import time
from typing import Any

log = logging.getLogger(__name__)

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
# Tried when MODEL keeps returning transient errors (503 overloaded / 429).
FALLBACK_MODEL = os.getenv("GEMINI_FALLBACK_MODEL", "gemini-3.5-flash")
# Per-request timeout. Without one, a stalled request hangs the caller forever.
TIMEOUT_S = float(os.getenv("GEMINI_TIMEOUT_S", "30"))

_PLACEHOLDER = "YOUR_GEMINI_API_KEY"
_clients: dict = {}  # one google.genai.Client per API key, created on first use
_preferred = 0  # index of the key that answered last; the next call starts there
_last_method = "fallback"  # tracks which backend answered last


def api_keys() -> list[str]:
    """Every usable key: GEMINI_API_KEY first, then GEMINI_API_KEYS (comma separated).

    Blank entries, the placeholder and duplicates are dropped. Keys from separate
    Google Cloud projects have separate quotas; keys in one project share it.
    """
    raw = [os.getenv("GEMINI_API_KEY") or ""] + (os.getenv("GEMINI_API_KEYS") or "").split(",")
    keys: list[str] = []
    for k in raw:
        k = k.strip()
        if k and k != _PLACEHOLDER and k not in keys:
            keys.append(k)
    return keys


def _api_key() -> str:
    """The first usable key, for callers that need just one (RAG embedder)."""
    keys = api_keys()
    return keys[0] if keys else ""


def has_key() -> bool:
    """True when at least one non-placeholder Gemini key is configured."""
    return bool(api_keys())


def _make_client(key: str):
    from google import genai  # imported lazily so the app boots without the SDK
    from google.genai import types

    return genai.Client(api_key=key, http_options=types.HttpOptions(timeout=int(TIMEOUT_S * 1000)))  # ms


def _get_client(key: str | None = None):
    """Return the shared client for `key` (default: the first key)."""
    key = key or _api_key()
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not configured.")
    if key not in _clients:
        _clients[key] = _make_client(key)
    return _clients[key]


# ---------------------------------------------------------------------------
# Retry and key rotation
# ---------------------------------------------------------------------------

# Overload and server hiccups: worth retrying the same key after a pause.
_TRANSIENT = re.compile(
    r"(500|503|504|INTERNAL|UNAVAILABLE|DEADLINE_EXCEEDED|high demand|"
    r"temporary|timed? ?out)",
    re.IGNORECASE,
)
# The key itself is the problem (quota, rate limit, invalid, blocked): move to the next key at once.
_KEY_PROBLEM = re.compile(
    r"(429|RESOURCE_EXHAUSTED|quota|rate.?limit|Too Many Requests|API key not valid|API_KEY_INVALID|"
    r"API key expired|PERMISSION_DENIED|401|403)",
    re.IGNORECASE,
)


def _config(json_mode: bool):
    if not json_mode:
        return None
    from google.genai import types

    return types.GenerateContentConfig(response_mime_type="application/json")


def _generate(contents: Any, *, json_mode: bool, retries: int = 2, delay: float = 1.2):
    """Try each model in turn (fast first) and, for each model, every key.

    A key that is out of quota, rate limited or invalid is skipped at once; an
    overloaded model is retried on the same key `retries` times. Any other error
    (a bad request) is raised straight away, since another key would fail the same way.
    """
    global _preferred
    keys = api_keys()
    if not keys:
        raise RuntimeError("GEMINI_API_KEY is not configured.")
    start = _preferred % len(keys)
    order = keys[start:] + keys[:start]
    config = _config(json_mode)
    models = [MODEL] + ([FALLBACK_MODEL] if FALLBACK_MODEL and FALLBACK_MODEL != MODEL else [])

    last_exc: Exception | None = None
    for model in models:
        for key in order:
            client = _get_client(key)
            wait = delay
            attempts = retries if model == MODEL else 1
            for attempt in range(1, attempts + 1):
                try:
                    resp = client.models.generate_content(model=model, contents=contents, config=config)
                    _preferred = keys.index(key)
                    return resp
                except Exception as exc:  # noqa: BLE001 — classify, then retry, rotate or raise
                    last_exc = exc
                    msg = str(exc)
                    n = keys.index(key) + 1
                    if _KEY_PROBLEM.search(msg):
                        log.warning("Gemini key %d of %d on %s: %s; trying the next key", n, len(keys), model, msg[:80])
                        break
                    if not _TRANSIENT.search(msg):
                        raise
                    log.warning("Gemini key %d on %s attempt %d failed (%s)", n, model, attempt, msg[:80])
                    if attempt < attempts:
                        time.sleep(wait)
                        wait *= 2.2
    assert last_exc is not None
    raise last_exc


# ---------------------------------------------------------------------------
# Public helpers
# ---------------------------------------------------------------------------

def _strip_fences(text: str) -> str:
    return text.replace("```json", "").replace("```", "").strip()


def last_method() -> str:
    """Return which backend answered the last generate call."""
    return _last_method


def available() -> bool:
    """True when any AI provider is configured: a Gemini key or a backup (Groq, GitHub Models)."""
    from core import llm_backups

    return has_key() or bool(llm_backups.configured())


def _backup(prompt: str, *, json_mode: bool, image: tuple[bytes, str] | None = None) -> str | None:
    """Ask the backup providers; returns their reply, or None when none is configured or all fail."""
    global _last_method
    from core import llm_backups

    if not llm_backups.configured():
        return None
    try:
        name, text = llm_backups.complete(prompt, json_mode=json_mode, image=image)
    except Exception as exc:  # noqa: BLE001
        log.warning("Backup providers failed: %s", exc)
        return None
    _last_method = name
    return text


def generate_text(prompt: str) -> str:
    """Plain-text generation: Gemini, then the backup providers, then local Qwen3."""
    global _last_method
    if has_key():
        try:
            resp = _generate(prompt, json_mode=False)
            text = (resp.text or "").strip()
            if text:
                _last_method = "gemini"
                return text
        except Exception as exc:
            log.warning("Gemini failed, trying backups: %s", exc)

    text = _backup(prompt, json_mode=False)
    if text:
        return text

    from core import local_llm
    if local_llm.is_available():
        _last_method = "local_llm"
        return local_llm.generate_text(prompt)

    raise RuntimeError("No AI provider is available.")


def generate_json(prompt: str) -> dict:
    """JSON generation: Gemini, then the backup providers, then local Qwen3."""
    global _last_method
    if has_key():
        try:
            resp = _generate(prompt, json_mode=True)
            text = resp.text or ""
            if text.strip():
                _last_method = "gemini"
                return json.loads(_strip_fences(text))
        except Exception as exc:
            log.warning("Gemini JSON failed, trying backups: %s", exc)

    text = _backup(prompt, json_mode=True)
    if text:
        return json.loads(_strip_fences(text))

    from core import local_llm
    if local_llm.is_available():
        _last_method = "local_llm"
        return local_llm.generate_json(prompt)

    raise RuntimeError("No AI provider is available.")


def generate_json_from_image(prompt: str, image_bytes: bytes, mime_type: str) -> dict:
    """Vision generation (invoice OCR): Gemini, then the backup providers. Raises when all fail."""
    global _last_method
    error: Exception | None = None
    if has_key():
        try:
            from google.genai import types

            contents = [
                types.Part.from_bytes(data=image_bytes, mime_type=mime_type or "image/jpeg"),
                prompt,
            ]
            resp = _generate(contents, json_mode=True)
            text = resp.text or ""
            if text.strip():
                _last_method = "gemini"
                return json.loads(_strip_fences(text))
            error = RuntimeError("Empty response from Gemini.")
        except Exception as exc:  # noqa: BLE001
            error = exc
            log.warning("Gemini vision failed, trying backups: %s", exc)

    text = _backup(prompt, json_mode=True, image=(image_bytes, mime_type or "image/jpeg"))
    if text:
        return json.loads(_strip_fences(text))
    raise RuntimeError(f"No AI provider could read the image ({error})")
