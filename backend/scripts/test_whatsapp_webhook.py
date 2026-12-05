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
import http.server
import sys
import threading
from pathlib import Path

import httpx

ASSETS = Path(__file__).resolve().parents[2] / "app" / "assets"
IMAGE = "whatsapp-demo-invoice.png"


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

    try:
        resp = httpx.post(
            f"{args.backend}/api/v1/webhooks/whatsapp",
            json={
                "message_id": "local-test",
                "from_number": "+910000000000",
                "media_url": f"http://127.0.0.1:{port}/{IMAGE}",
                "text": "",
            },
            timeout=120,
        )
    finally:
        server.shutdown()

    print(f"HTTP {resp.status_code}")
    print(resp.json().get("reply", resp.text))


if __name__ == "__main__":
    main()
