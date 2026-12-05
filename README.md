# ₹ CA in Your Pocket

**AI GST diagnostics for small traders. Find out why your Input Tax Credit is blocked, in Hindi, English or Marathi.**

🔗 **Landing page:** https://crriminson.github.io/pocket-ca/

Built at the **KLEOS 2026 hackathon** (RAIT ACM).

---

## The problem

Every month, small businesses in India lose Input Tax Credit (ITC) they're legally owed. The GST portal shows that credit is missing but never explains why. Invoices arrive as WhatsApp photos, printed bills and scanned PDFs, while GSTR-2B only lists what suppliers chose to file. Working out the gap usually means paying a CA ₹15k–40k a month.

## What it does

Upload your GSTR-2B and a batch of invoices. The app:

1. **Reads** every invoice with Gemini vision, whether it's a camera shot, a PDF or a WhatsApp image.
2. **Matches** each line item against GSTR-2B at the HSN level.
3. **Explains** every blocked rupee as an action card: the amount, the reason, the IMS action to take and a ready-to-send WhatsApp message for the supplier.

### Features

- **Missing-transaction detection**: catches suppliers who never filed, a loss the portal can't show you.
- **HSN, tax rate and Place of Supply mismatches** found by line-item matching.
- **Section 17(5) blocked credit** flags (catering, vehicles, club memberships).
- **Early warnings** for credit at risk before the filing deadline.
- **Ask a CA**: an AI chat for GST questions, backed by a ChromaDB RAG pipeline (Gemini, with a local Ollama fallback).
- **WhatsApp bot**: forward an invoice photo and get an instant ITC verdict (Meta Cloud API).
- **Three languages**: Hindi, English and Marathi via Sarvam AI.
- **App lock** with a PIN or biometrics, plus offline-aware UI.

---

## Tech stack

| Layer | Stack |
|---|---|
| Mobile app | React Native, Expo, TypeScript, React Navigation |
| Backend | FastAPI, SQLAlchemy (SQLite), Alembic, SlowAPI rate limiting |
| AI | Google Gemini (vision OCR and chat), ChromaDB RAG, Ollama fallback, Sarvam AI translation |
| Integrations | WhatsApp Cloud API webhooks |
| Landing page | Static HTML and CSS on GitHub Pages |

## Project structure

```
app/        React Native (Expo) mobile app
backend/    FastAPI service: OCR, extraction, reconciliation, AI routes, WhatsApp webhooks
landing/    Static landing page (deployed to GitHub Pages)
demoData/   Sample GSTR-2B CSVs covering the different mismatch cases
docs/       PRD, TRD, design system, user flow and security notes
```

---

## Running locally

Needs Python 3.12+ and Node 20+.

### 1. Keys

| Variable | File | Needed for |
|---|---|---|
| `GEMINI_API_KEY` | `backend/.env` | Invoice reading, Ask a CA, AI insights. Get one at [Google AI Studio](https://aistudio.google.com/apikey). |
| `KLEOS_API_KEY` | `backend/.env` | Shared secret between app and backend. Make up any random string. |
| `EXPO_PUBLIC_API_KEY` | `app/.env` | **The same value as `KLEOS_API_KEY`**, or every request fails with 401. |
| `EXPO_PUBLIC_SARVAM_KEY` | `app/.env` | Optional. Hindi/Marathi translation. |
| `WHATSAPP_*` | `backend/.env` | Optional. Only for the WhatsApp bot, see below. |

Copy the examples and fill them in:

```bash
cp backend/.env.example backend/.env
cp app/.env.example app/.env
```

### 2. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python scripts/load_dummy_dataset.py      # loads demo GSTR-2B data into backend/kleos.db
uvicorn main:app --reload --port 8000
```

API docs are at http://localhost:8000/docs; a health check is at `/api/health`.

### 3. Mobile app

```bash
cd app
npm install
npx expo start
```

Press `w` for the web build, or scan the QR code with Expo Go. For Expo Go on a phone, the phone must be on the same Wi-Fi and the backend must listen on your LAN: start it with `--host 0.0.0.0`. The app finds the backend automatically; set `EXPO_PUBLIC_AI_API_URL` only for a deployed backend.

### 4. Try it with demo data

Upload any CSV from `demoData/`. Each one triggers a different scenario: clean, all blocked, a missing supplier, an HSN mismatch, a rate mismatch, or a realistic mix. `demoData/invoices.html` has matching printable invoices.

### Tests

```bash
cd app && npm test                  # matching engine, CSV parser, GST deadlines
cd backend && pip install pytest && pytest
```

---

## WhatsApp bot

The bot reads an invoice photo sent on WhatsApp, matches it against the GSTR-2B data in the backend's database and replies with a verdict.

**Try it without Meta:** with the backend running and demo data loaded,

```bash
cd backend
python scripts/test_whatsapp_webhook.py
```

**Connect a real WhatsApp number:**

1. On [Meta for Developers](https://developers.facebook.com), create a Business app and add the WhatsApp product.
2. From WhatsApp → API Setup, copy the access token and the **Phone number ID** into `WHATSAPP_ACCESS_TOKEN` and `WHATSAPP_PHONE_ID`. Add your own number as a test recipient.
3. Copy App Settings → Basic → App Secret into `WHATSAPP_APP_SECRET`, and set `WHATSAPP_VERIFY_TOKEN` to any random string. Restart the backend.
4. Meta must reach the backend over HTTPS. For local testing, run a tunnel:

   ```bash
   cloudflared tunnel --url http://localhost:8000
   ```

   The URL changes each time the tunnel restarts; deploy the backend for a fixed one.
5. In WhatsApp → Configuration, set the callback URL to `https://<tunnel-or-host>/api/v1/webhooks/whatsapp`, enter your verify token, and subscribe to the **messages** field.

The temporary access token expires after 24 hours; create a System User token in Business Settings for a lasting one.

---

## Troubleshooting

- **Every app request fails with 401:** `EXPO_PUBLIC_API_KEY` in `app/.env` doesn't match `KLEOS_API_KEY` in `backend/.env`. Restart Expo after changing it.
- **AI answers sound generic:** the response has `"method": "fallback"`, meaning Gemini failed. Check the backend log for the reason; a bad key or an unavailable model (override with `GEMINI_MODEL`) are the usual causes.
- **WhatsApp bot says to import GSTR-2B first:** the database is empty. Run `python scripts/load_dummy_dataset.py`.
- **Windows: "DLL load failed … An Application Control policy has blocked this file":** Smart App Control is blocking a compiled package. For SQLAlchemy, reinstall without its C extension (`set DISABLE_SQLALCHEMY_CEXT=1` then `pip install --force-reinstall --no-binary sqlalchemy sqlalchemy`); for `grpcio`, a different version (e.g. `pip install grpcio==1.76.0`) may load.

---

## Team

- [@Crriminson](https://github.com/Crriminson)
- [@AtharvK-28](https://github.com/AtharvK-28)
