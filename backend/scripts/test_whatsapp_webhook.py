"""
scripts/test_whatsapp_webhook.py

Send the demo invoice photo through the WhatsApp webhook without Meta.

It serves app/assets/whatsapp-demo-invoice.png on a throwaway local port and
posts the webhook's simplified test payload, so the full pipeline runs:
image download -> OCR (Gemini) -> match against GSTR-2B -> reply text.

Usage
-----
    # Backend running on :8000 with GSTR-2B data loaded
    # (python scripts/load_dummy_dataset.py), then:
    cd backend
    python scripts/test_whatsapp_webhook.py [--backend http://localhost:8000]

With WHATSAPP_ACCESS_TOKEN unset, the backend logs instead of sending the
reply, and the reply text is printed here.
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import hmac
import http.server
import json
import os
import sys
import threading
from pathlib import Path

import httpx

BACKEND_DIR = Path(__file__).resolve().parents[1]
ASSETS = BACKEND_DIR.parent / "app" / "assets"
IMAGE = "whatsapp-demo-invoice.png"


def _env_value(name: str) -> str:
    """Read a value from the environment, else from backend/.env."""
    if os.getenv(name):
        return os.environ[name].strip()
    env_file = BACKEND_DIR / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            if line.startswith(f"{name}="):
                return line.split("=", 1)[1].strip()
    return ""


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args) -> None:  # keep output to the reply only
        pass


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[1])
    parser.add_argument("--backend", default="http://localhost:8000")
    args = parser.parse_args()

    sys.stdout.reconfigure(encoding="utf-8")  # replies contain emoji / ₹

    handler = functools.partial(_QuietHandler, directory=str(ASSETS))
    server = http.server.HTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]

    body = json.dumps({
        "message_id": "local-test",
        "from_number": "+910000000000",
        "media_url": f"http://127.0.0.1:{port}/{IMAGE}",
        "text": "",
    }).encode()
    headers = {"Content-Type": "application/json"}
    # Sign like Meta does when the backend checks signatures (WHATSAPP_APP_SECRET set).
    secret = _env_value("WHATSAPP_APP_SECRET")
    if secret:
        digest = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
        headers["X-Hub-Signature-256"] = f"sha256={digest}"

    try:
        resp = httpx.post(
            f"{args.backend}/api/v1/webhooks/whatsapp",
            content=body,
            headers=headers,
            timeout=150,
        )
    finally:
        server.shutdown()

    print(f"HTTP {resp.status_code}")
    print(resp.json().get("reply", resp.text))


if __name__ == "__main__":
    main()
