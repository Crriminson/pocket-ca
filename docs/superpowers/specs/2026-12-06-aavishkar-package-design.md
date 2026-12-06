# Aavishkar presentation package: design

**Date:** 2026-12-06 · **Deadline:** convention in a few days; the poster must go to print first.
**Entry:** Aavishkar (University of Mumbai research convention). Category 2: Commerce, Management and Law. Level: UG.

## Intent

Present Pocket CA to judges (commerce, finance and law PhDs) so it scores well against the official rubric, with a working phone demo as the "model". Everything must look polished and impressive, and every claim must be true and defensible in the 3-minute Q&A.

## Rules that constrain everything (official 2024-25 rules)

- **Anonymity:** no student names and no college on the poster, slides, model, video or handout. Self-introduction by slot number only. A breach means disqualification.
- **Poster:** 1 m × 1 m, Annexure-1 header: "Aavishkar / Inter-Collegiate / Institute / Department Research Convention", Category, Level, Slot No. Legible from 1 m.
- **Poster round:** 3 min presentation + 3 min judges' questions. Working models get more weightage.
- **Podium round** (selected projects only): 7 min (bell at 6) + 3 min questions. Annexure-2 first slide. Minimal text. English, Hindi or Marathi; carry fonts.
- **Scoring (100):** Innovation 30 · Economic efficiency & social relevance 20 · Rationale 10 · Research design & methodology 10 · Organization 10 · Presentation skills 10 · Overall impact 10.

## Goals

1. **Phone demo** of every feature, on the user's own phone, reliable at the venue.
2. **Poster** (1 m × 1 m, print-ready PDF): diagram-led, little text, covering problem, solution, how it works, architecture, market, business model, moats, research results and impact.
3. **Handout** (2–4 A4 pages, PDF): moats, unique features, market analysis, research results and diagrams, for the judges to keep.
4. **Deck** (.pptx) for the 7-minute podium round, plus appendix slides for likely questions.
5. **Q&A bank:** every question we can foresee, GST-law heavy, with short answers.
6. **Demo video** (60–90 s) as a backup to the live demo and for the deck.

## Non-goals (now)

- Installing PaddleOCR and running it in the demo (later, when there's time).
- User accounts or multi-user data, public hosting, an iOS app.

## Anti-goals (a failure even if it looks good)

- Any name, college or identifying link on any material, the app included.
- Any number or claim we can't source or reproduce. Market figures carry a source; results come from a real run.
- Saying the live demo runs on PaddleOCR (it runs on Gemini Vision).
- A demo with a single point of failure and no backup.

## Approaches considered

- **A. Shared story kit first, then lay it out per format** *(chosen)*. One narrative, one sourced fact sheet, one diagram set and one results set feed the poster, handout and deck. Consistent everywhere, diagrams made once.
- **B. Build each deliverable separately in parallel.** A faster first draft, but numbers and wording drift between pieces, and three times the diagram work.

For the phone: **Expo Go** as the same-day safety net **and** an **APK** via Expo's cloud build for the real demo (chosen: both).

PaddleOCR: presented as implemented (true: `backend/core/ocr.py`, wired into the webhook and `/api/analyze-invoice`, tuned from 40 s to 24 s on CPU per its notes) in a "two-engine OCR" architecture. Not shown as running live, no unmeasured PaddleOCR metrics. The Q&A prep has the honest answer to "which engine is running?".

## The plan, in order

**Day 1: facts, results, poster**
1. **Anonymise the app:** rename "Kleos" to "Pocket CA" (`app.json` name, the PDF export footer "KLEOS 2026", any visible string). No repo or README QR codes.
2. **Research run** (`docs/aavishkar/research/`): reading accuracy of Gemini Vision on the demo invoices (field-level vs ground truth: GSTIN, invoice number, date, taxable value, tax, HSN) and latency; detection by the matching engine across the 6 GSTR-2B scenarios in `demoData/`. Raw outputs are kept so every number can be reproduced.
3. **Story kit** (`docs/aavishkar/story.md`): problem; rationale and literature (GST/IMS rules from official CBIC/GSTN sources, MSME statistics); gap; hypothesis; method; findings; market sizing (TAM/SAM/SOM, sourced, assumptions labelled); business model (pricing marked as our assumption); moats; social relevance; roadmap. Every figure has a source line.
4. **Diagram set** (SVG, one visual style from `docs/DESIGN_SYSTEM.md`): problem flow, user journey, architecture (two-engine OCR → extraction → HSN-level matching → IMS recommendation → multilingual explanation → app and WhatsApp), market funnel, business model, moats, results charts.
5. **Poster:** 1000 × 1000 mm print PDF, Annexure-1 header, Slot No. left blank to write in. Shown to the user before it goes to print.

**Day 2: phone and handout**
6. **Phone:** Expo Go connected through the ngrok domain; then the APK via EAS (the user logs into Expo). Walk every feature on the phone and fix what breaks. Add Sarvam if the key arrives.
7. **Handout:** 2–4 A4 pages from the story kit.

**Day 3: deck, Q&A, video, rehearsal**
8. **Deck** (.pptx): Annexure-2 first slide, about 10 main slides for 7 minutes, appendix slides.
9. **Q&A bank** (`docs/aavishkar/qa.md`), mapped to the rubric.
10. **Demo video:** script and shot list from me, phone screen recording by the user, captions. No identity.
11. **Demo-day kit:** checklist; backups (phone hotspot, the video, the printed handout); a 3-minute poster pitch script.

## Decided by the user

Approach A; both phone options; PaddleOCR presented as implemented, not installed now; category and level as above.

## Left to the builder (my calls; the user can correct)

- Language: English, with Hindi/Marathi app screenshots to show the multilingual angle.
- Visual style: the app's existing design system, so the poster, deck and app look like one product.
- Tools: SVG diagrams; poster and handout as HTML rendered to PDF; deck as .pptx.

## Open, needs the user

- The exact day the poster must go to the printer, and the file format the print shop wants.
- An Expo account login for the APK (the user does the login).
- Sarvam key (optional, for live translation).
- Who records the phone screen for the demo video.
