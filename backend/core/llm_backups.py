"""
core/llm_backups.py — backup AI providers used when every Gemini key is out.

Both speak the OpenAI chat-completions format, so one small client covers them:

  1. Groq            GROQ_API_KEY         https://console.groq.com/keys
  2. GitHub Models   GITHUB_MODELS_TOKEN  a GitHub token with the "Models" read permission

A provider without its key in the environment is skipped. Models can be
overridden per provider with the *_MODEL variables below. Callers go through
core.gemini, which tries Gemini first and these second.
"""
from __future__ import annotations

import base64
import logging
import os

import httpx

log = logging.getLogger(__name__)

TIMEOUT_S = float(os.getenv("BACKUP_LLM_TIMEOUT_S", "45"))

PROVIDERS: list[dict] = [
    {
        "name": "groq",
        "url": "https://api.groq.com/openai/v1/chat/completions",
        "key_env": "GROQ_API_KEY",
        "text_env": "GROQ_TEXT_MODEL", "text_default": "openai/gpt-oss-120b",
        "vision_env": "GROQ_VISION_MODEL", "vision_default": "qwen/qwen3.8-27b",
        "headers": {},
    },
    {
        "name": "github",
        "url": "https://models.github.ai/inference/chat/completions",
        "key_env": "GITHUB_MODELS_TOKEN",
        "text_env": "GITHUB_MODELS_MODEL", "text_default": "openai/gpt-4o-mini",
        "vision_env": "GITHUB_MODELS_MODEL", "vision_default": "openai/gpt-4o-mini",
        "headers": {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"},
    },
]


def _key(provider: dict) -> str:
    return (os.getenv(provider["key_env"]) or "").strip()


def configured() -> list[str]:
    """Names of the backup providers that have a key set, in the order they are tried."""
    return [p["name"] for p in PROVIDERS if _key(p)]


def _post(provider: dict, key: str, body: dict) -> str:
    """Send one chat-completions request and return the reply text."""
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json",
               "User-Agent": "pocket-ca-backend", **provider["headers"]}
    r = httpx.post(provider["url"], json=body, headers=headers, timeout=TIMEOUT_S)
    if r.status_code >= 400:
        raise RuntimeError(f"{provider['name']} HTTP {r.status_code}: {r.text[:200]}")
    return (r.json()["choices"][0]["message"].get("content") or "").strip()


def complete(prompt: str, *, json_mode: bool, image: tuple[bytes, str] | None = None) -> tuple[str, str]:
    """Ask each configured backup in turn. Returns (provider name, reply text).

    `image` is (bytes, mime type) for invoice reading; it switches to the
    provider's vision model. Raises RuntimeError when no provider answers.
    """
    last: Exception | None = None
    for p in PROVIDERS:
        key = _key(p)
        if not key:
            continue
        if image is not None:
            data, mime = image
            url = f"data:{mime or 'image/jpeg'};base64,{base64.b64encode(data).decode()}"
            content: object = [{"type": "text", "text": prompt}, {"type": "image_url", "image_url": {"url": url}}]
            model = os.getenv(p["vision_env"]) or p["vision_default"]
        else:
            content = prompt
            model = os.getenv(p["text_env"]) or p["text_default"]
        body: dict = {"model": model, "messages": [{"role": "user", "content": content}], "temperature": 0.2}
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        try:
            text = _post(p, key, body)
            if text:
                return p["name"], text
            last = RuntimeError(f"{p['name']} returned an empty reply")
        except Exception as exc:  # noqa: BLE001 — try the next provider
            last = exc
            log.warning("Backup provider %s failed: %s", p["name"], str(exc)[:120])
    raise RuntimeError(f"No backup AI provider answered ({last})")
