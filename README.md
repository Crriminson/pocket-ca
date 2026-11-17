# ₹ CA in Your Pocket

**AI GST diagnostics for small traders. Find out why your Input Tax Credit is blocked, in Hindi, English or Marathi.**

🔗 **Landing page:** https://crriminson.github.io/pocket-ca/

Built at the **KLEOS 2026 hackathon** (RAIT ACM).

---

## The problem

Every month, small businesses in India lose Input Tax Credit (ITC) they're legally owed. The GST portal shows that credit is missing but never explains why. Invoices arrive as WhatsApp photos, printed bills and scanned PDFs, while GSTR-2B only lists what suppliers chose to file. Working out the gap usually means paying a CA ₹15k–40k a month.

## What it does

Upload your GSTR-2B and a batch of invoices. The app:

1. **Reads** every invoice with OCR and Gemini vision, whether it's a camera shot, a PDF or a WhatsApp image.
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
| Backend | FastAPI, SQLAlchemy, Alembic, SlowAPI rate limiting |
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

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

Create `backend/.env`:

```env
GEMINI_API_KEY=your-key
# Optional
KLEOS_API_KEY=
WHATSAPP_ACCESS_TOKEN=
WHATSAPP_PHONE_ID=
WHATSAPP_VERIFY_TOKEN=
WHATSAPP_APP_SECRET=
```

```bash
uvicorn main:app --reload --port 8000
```

API docs are then at http://localhost:8000/docs.

### Mobile app

```bash
cd app
npm install
npx expo start
```

Open it in Expo Go on your phone (same Wi-Fi as the backend) or press `w` for the web build. To point the app at a deployed backend, set `EXPO_PUBLIC_AI_API_URL`.

### Try it with demo data

Upload any CSV from `demoData/`. Each one triggers a different scenario: clean, all blocked, a missing supplier, an HSN mismatch, a rate mismatch, or a realistic mix.

---

## Team

- [@Crriminson](https://github.com/Crriminson)
- [@AtharvK-28](https://github.com/AtharvK-28)
