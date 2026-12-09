# Demo setup: laptop backend + ngrok + WhatsApp

How to run the full demo from one Windows laptop: the FastAPI backend runs on the laptop, an ngrok tunnel gives it a fixed public HTTPS address, and the WhatsApp bot and phones talk to that address.

```
phone (app / WhatsApp)  ──►  Meta / internet  ──►  https://<your-domain>.ngrok-free.dev  ──►  ngrok on laptop  ──►  backend :8000
```

Real values (keys, tokens, the ngrok domain, Meta IDs) live only in `backend/.env`, which is gitignored. This repo is public: never commit them.

---

## Before each demo

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start-demo.ps1
```

It opens two windows, **pocket-ca backend** and **pocket-ca ngrok**, and then checks that:

- the backend answers on `http://127.0.0.1:8000`,
- the public ngrok URL reaches it,
- Meta's webhook verification works through the tunnel.

All three should show `[OK]`. To re-check later without starting anything, add `-CheckOnly`. To stop, close the two windows.

Then send the demo invoice (`app/assets/whatsapp-demo-invoice.png`) to the WhatsApp test number. You should get "Reading your invoice…" and then the verdict, *Ramesh Traders · ₹2,400 ITC blocked*, within about 10 seconds.

### Checklist

- [ ] Laptop plugged in, sleep turned off (Settings → System → Power → *never* while plugged in), on a reliable network.
- [ ] `start-demo.ps1` shows three `[OK]`.
- [ ] Demo GSTR-2B data is loaded: the demo invoice gets a verdict, not "import your GSTR-2B".
- [ ] Every phone that will message the bot is in Meta's recipient list (max 5 on the test number).
- [ ] Gemini quota: billing on in Google AI Studio if many people will use it at once.

---

## One-time setup

Done once per laptop. Steps marked *(done)* were completed for the current demo laptop.

### 1. Backend

Follow **Running locally** in the [README](../README.md): create the venv, install requirements, fill `backend/.env` from `backend/.env.example`, and load demo data:

```powershell
cd backend
venv\Scripts\python scripts\load_dummy_dataset.py
```

### 2. ngrok *(done)*

1. Install: `winget install Ngrok.Ngrok`, then `ngrok update`. winget may install an old agent, and ngrok's servers reject old agents.
2. Sign up at ngrok.com, then add your authtoken (it stays in `%LOCALAPPDATA%\ngrok\ngrok.yml`):
   ```powershell
   ngrok config add-authtoken <token from dashboard.ngrok.com>
   ```
3. In the ngrok dashboard, open **Domains** and claim your free static domain.
4. Put it in `backend/.env`: `NGROK_DOMAIN=<your-domain>.ngrok-free.dev`

A static domain matters: the WhatsApp webhook and the app's build both point at it, so it must not change between restarts. The domain belongs to one ngrok account, and only that account's authtoken can use it.

### 3. WhatsApp (Meta) *(done)*

1. **App:** developers.facebook.com → a Business-type app with the WhatsApp product. API Setup gives the test number, its **Phone number ID** (`WHATSAPP_PHONE_ID`) and the **WhatsApp Business Account ID**.
2. **App secret:** App Settings → Basic → App Secret → `WHATSAPP_APP_SECRET`. The backend uses it to reject webhook calls that don't come from Meta.
3. **Verify token:** any random string → `WHATSAPP_VERIFY_TOKEN`.
4. **Permanent token:** the token on API Setup expires in 24 h. Use a System User token instead:
   business.facebook.com → Settings → Users → **System users** → Add (Admin) → **Assign assets**: the WhatsApp account and the app, both with Full control → **Generate token**: your app, expiration **Never**, permissions `whatsapp_business_messaging` and `whatsapp_business_management` → `WHATSAPP_ACCESS_TOKEN`.
5. **Register the number** for the Cloud API. Needed if its status shows `PENDING` or API Setup says "There was a problem registering". The PIN becomes the number's two-step verification PIN; save it as `WHATSAPP_PIN`.
   ```
   POST https://graph.facebook.com/v25.0/<PHONE_NUMBER_ID>/register
   Authorization: Bearer <WHATSAPP_ACCESS_TOKEN>
   {"messaging_product": "whatsapp", "pin": "<6 digits>"}
   ```
   `GET /<PHONE_NUMBER_ID>?fields=status` should then show `CONNECTED`.
6. **Subscribe your app** to the WhatsApp account's events, so messages reach your webhook:
   ```
   POST https://graph.facebook.com/v25.0/<WABA_ID>/subscribed_apps
   ```
7. **Point the webhook at the tunnel.** Start the tunnel first (`start-demo.ps1`), since Meta checks the URL immediately. Either set it in the dashboard (WhatsApp → Configuration: callback `https://<NGROK_DOMAIN>/api/v1/webhooks/whatsapp`, your verify token, subscribe to **messages**), or set it for just this WhatsApp account:
   ```
   POST https://graph.facebook.com/v25.0/<WABA_ID>/subscribed_apps
   override_callback_uri=https://<NGROK_DOMAIN>/api/v1/webhooks/whatsapp
   verify_token=<WHATSAPP_VERIFY_TOKEN>
   ```
8. **Add recipients:** API Setup → "To" → Manage phone number list. The test number only talks to these numbers, up to 5.
9. **Open the chat.** Searching for a test number in WhatsApp often says it isn't on WhatsApp. Have it message you first with the `hello_world` template (API Setup → Send message), then reply in that chat.

### 4. Sarvam (optional)

Key from dashboard.sarvam.ai → `EXPO_PUBLIC_SARVAM_KEY` in `app/.env`, for Hindi and Marathi translation.

---

### 5. Backup Gemini keys (recommended)

One free-tier key can run out mid-demo. List more in `backend/.env`:

```
GEMINI_API_KEY=<main key>
GEMINI_API_KEYS=<backup 1>,<backup 2>
```

When a key is out of quota, rate limited or invalid, the backend moves to the next one at once and remembers which key worked. Make each backup in a **separate Google Cloud project** (or another Google account) at aistudio.google.com/apikey: keys in the same project share one quota. If every key fails, the AI features fall back to their offline answers. Restart the backend after editing `.env`.

### 6. The Android APK (works from any network)

The APK must know the ngrok address, because on another network it cannot find the laptop by its local IP.

1. In `app/.env`, set `EXPO_PUBLIC_AI_API_URL=https://<your ngrok domain>` (for Expo Go testing).
2. The APK is built on Expo's servers, which never receive `app/.env` (it is gitignored). Store the same values as Expo environment variables, once, after `npx eas-cli login`:

   ```powershell
   cd app
   npx eas-cli env:create --environment preview --name EXPO_PUBLIC_AI_API_URL --value https://<your ngrok domain> --visibility plaintext
   npx eas-cli env:create --environment preview --name EXPO_PUBLIC_API_KEY --value <same as POCKETCA_API_KEY> --visibility sensitive
   npx eas-cli env:create --environment preview --name EXPO_PUBLIC_SARVAM_KEY --value <Sarvam key> --visibility sensitive
   ```

   `eas.json`'s `preview` profile already points at that environment. Never put these values in `eas.json`: the repo is public.
3. Build: `npx eas-cli build --platform android --profile preview`. Install the APK from the link it prints.
4. Test on mobile data with Wi-Fi off: if a scan works there, it will work at the venue.

## Moving the demo to another laptop

The Meta setup doesn't need redoing: it points at the ngrok domain, not at a laptop. Copy the settings over and reinstall the software.

### What to copy

| File | What's in it | Notes |
|---|---|---|
| `backend/.env` | Gemini key, `POCKETCA_API_KEY`, all `WHATSAPP_*` values incl. the PIN, `NGROK_DOMAIN` | Required |
| `app/.env` | `EXPO_PUBLIC_API_KEY` (must equal `POCKETCA_API_KEY`), Sarvam key | Required for the app |
| `backend/pocketca.db` | The loaded GSTR-2B data and saved verdicts | Optional: copy it, or reload the demo data (step 4) |

**Not in these files:** the ngrok login. It lives in ngrok's own config, so add it again in step 3.

**Move the `.env` files securely**, by USB or a password manager's secure sharing, not over WhatsApp, email or chat. The WhatsApp token never expires and lets anyone send messages as the bot. Never commit them: this repo is public.

### Steps on the new laptop

1. Install Git, Python 3.12+ and Node 20+, then clone the repo.
2. Put the two `.env` files in place (`backend/.env`, `app/.env`), then install dependencies:
   ```powershell
   cd backend
   python -m venv venv
   venv\Scripts\python -m pip install -r requirements.txt
   cd ..\app
   npm install
   ```
   On Windows 11 with Smart App Control, some packages may fail to load. See the README's Troubleshooting section.
3. Install ngrok and log in with **the same ngrok account**; the domain only works with that account's authtoken:
   ```powershell
   winget install Ngrok.Ngrok
   ngrok update
   ngrok config add-authtoken <token from dashboard.ngrok.com>
   ```
   Open a new PowerShell window after installing so `ngrok` is on PATH.
4. If you didn't copy `pocketca.db`, load the demo data:
   ```powershell
   cd backend
   venv\Scripts\python scripts\load_dummy_dataset.py
   ```
5. Run `scripts\start-demo.ps1`. Three `[OK]`s means the new laptop is ready; send the demo invoice to the bot to confirm.

### Only one laptop at a time

The ngrok domain can be served by only one running tunnel. If ngrok is still running on the old laptop, the new one fails to start its tunnel. Close the **pocket-ca ngrok** window on the old laptop first, and the backend window too, since without the tunnel it's unreachable anyway.

### If a secret leaks

| Secret | How to replace it |
|---|---|
| WhatsApp token | Business Settings → System users → your system user → revoke the token, then generate a new one (setup step 4) |
| App secret | App Settings → Basic → App Secret → **Reset** |
| Gemini key | Google AI Studio → API keys → delete it and create a new one |
| ngrok authtoken | dashboard.ngrok.com → Authtokens → revoke and create a new one; run `ngrok config add-authtoken` again |
| `POCKETCA_API_KEY` | Set a new random value in **both** `backend/.env` and `app/.env` (as `EXPO_PUBLIC_API_KEY`) |

Restart `start-demo.ps1` after changing anything in `backend/.env`.

---

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `[FAIL] Backend answers locally` | Read the **pocket-ca backend** window. Usually a missing package (`pip install -r requirements.txt`) or port 8000 already in use. |
| `[FAIL] Public URL…` and ngrok shows `ERR_NGROK_320` | The domain belongs to a different ngrok account than your authtoken. Use your own account's domain. |
| ngrok says the agent version is too old | `ngrok update` |
| Bot never replies, but Meta's webhook check passed | The app isn't subscribed to the WhatsApp account (setup step 6), or the sender isn't in the recipient list. |
| Bot replies only "Reading your invoice…", then an error | Gemini failed on both models. Check the backend window; usually quota (429) or an outage. |
| Bot says to import GSTR-2B first | Demo data not loaded: `venv\Scripts\python scripts\load_dummy_dataset.py` |
| Meta API returns "Object with ID … does not exist" | The token can't see that number. Use the System User token (setup step 4). |
| Number status `PENDING` | Register it (setup step 5). |

The local bot test, without WhatsApp, runs the same pipeline:

```powershell
cd backend
venv\Scripts\python scripts\test_whatsapp_webhook.py
```

---

## Not ready yet for the demo

- **Installable app.** The APK build is set up (step 6) but needs an Expo login to run. iPhones can't install APKs; the plan for them is the web version through a link.
- **Shared data.** Everyone is matched against the same demo GSTR-2B data; there are no user accounts.
- **ngrok's warning page.** On the free tier, browsers get a "You are about to visit" page first. API calls from the APK aren't affected; a web version served through ngrok would need to handle it.
