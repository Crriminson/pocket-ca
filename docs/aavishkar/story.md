# Pocket CA: the story

Single source for the poster, handout, deck and pitch. Numbers come from
`facts.md` (F*, L*, A*) or `research/results.json` (marked **[R]**).

## One-liner

**Photograph a purchase invoice. Pocket CA tells a small business, in its own
language, whether it will get its GST input tax credit, why not, and exactly
what to click on the GST portal.**

## Problem

- Since 2022, a business can claim input tax credit (ITC) only if its supplier
  has reported the invoice and it shows up in the buyer's GSTR-2B (L1).
- Since Oct 2024, the buyer must also act on each invoice in the Invoice
  Management System: Accept, Reject or Pending (L4).
- Miss it, or claim the wrong one, and the credit is lost after the s.16(4)
  deadline (L2): real cash, for a business that runs on thin working capital (R1).
- Checking means comparing every paper invoice line by line (GSTIN, number,
  HSN, rate, tax) against a portal export. Small owners pay a CA ₹500–₹5,000 a
  month (F7), or don't check at all.

## Rationale and literature

Blocked or delayed ITC is a documented MSME working-capital burden (R1, R2), and
compliance costs fall hardest on small firms (R3). The law (L1, L4) has moved
the matching job onto the buyer; the tools for it are built for accountants
and desktops, not for a shop owner with a phone.

## Gap

Existing GST software reconciles 2B against purchase *registers* someone has
already typed in. Nobody starts from the **paper invoice in the owner's hand**,
explains the mismatch in plain Hindi, and maps it to the IMS button.

## Hypothesis

A phone photo of a GST invoice can be read accurately enough, and matched against
GSTR-2B precisely enough, for a non-expert to take the correct IMS action
without a CA.

## Method

1. Read: invoice photo → fields (GSTIN, number, date, values, tax, HSN), with
   GSTIN checksum validation.
2. Match: against GSTR-2B at the **HSN line level**: missing supplier, wrong
   HSN, wrong rate, tax delta, place of supply, s.17(5) blocked credit.
3. Recommend: the IMS action (Accept / Reject / Pending-Hold) and the ITC at stake.
4. Explain: plain-language reason in English or Hindi, plus a ready
   WhatsApp message to the supplier.
5. Measure: 8 demo invoices × 3 reads, and 6 GSTR-2B scenarios with planted
   mismatches (see `research/RESULTS.md`).

## Findings [R]

- **168 / 168 fields read correctly** (8 invoices × 3 reads × 7 fields), 0 failed calls.
- **Median 1.73 s** per invoice read.
- **3 of 3 planted ITC amounts found exactly** (₹2,700 missing supplier, ₹2,400
  HSN mismatch, ₹720 rate mismatch). **0 false alarms** on a clean 2B.
- **One miss found by the study:** a 2B entry filed as IGST against an invoice
  charging CGST + SGST for the same total. Next fix: a tax-head check.
- Limits: clean renders, not crumpled photos; small n; synthetic scenarios.

## Solution and unique features

- **Two-engine reading:** PaddleOCR (offline, on our own server) and Gemini
  Vision. The live demo uses Gemini Vision for speed.
- **HSN-level matching**, not just invoice totals.
- **IMS-native:** every result ends in Accept / Reject / Pending.
- **Languages:** reasons and actions in English and हिंदी; the app interface also in मराठी.
- **WhatsApp bot:** send a photo, get the verdict back in the same chat; no app needed.
- **Early warning** before the s.16(4) deadline.
- **Ask a CA:** answers grounded in GST law text (retrieval over the Act and
  circulars), not free-form chat.
- **Supplier nudge:** one tap drafts the message asking the supplier to fix it.
- Private by design: app lock, data on the device, nothing sold.

## Market (TAM / SAM / SOM)

- **TAM:** 1.49 crore normal GST taxpayers, who claim ITC (F2).
- **SAM:** ≈1.14 crore owner-run proprietorships (F4 × F2, **assumption A1**).
- **SOM:** ≈57,000 businesses in 3 years (0.5% of SAM, **assumption A2**).
- Home market first: Maharashtra, 20.6 lakh active taxpayers (F5).

## Business model

- **Freemium app:** free scans each month, then **₹199/month** (**assumption A3**),
  under the lowest CA fee (F7).
- **CA partner plan:** a CA manages many small clients from one dashboard.
- **WhatsApp channel** as the low-friction entry point.
- At SOM: ≈₹13.6 crore a year (**A4**).

## Moats

1. **Data loop:** every corrected mismatch improves the matching rules for that
   supplier and HSN.
2. **Law-encoded engine:** IMS, s.16(2)(aa), s.16(4), s.17(5) built in, and
   updated as rules change.
3. **Vernacular explanation:** reason to action in Hindi; Marathi interface
   (Marathi reason text is on the roadmap).
4. **Distribution through WhatsApp and CAs**, where small owners already are.
5. **Offline engine** (PaddleOCR) so cost per scan can fall to near zero.

## Social relevance

Formal credit and cash flow for the smallest GST payers; fewer lost credits;
compliance without paying for expertise; works in the owner's own language.

## Roadmap

Tax-head check (from our finding) → real-photo accuracy study → PaddleOCR as the
default engine → GSTR-2B import straight from the portal → CA dashboard.

## Limitations (say them before a judge does)

Clean-render evaluation; 8 invoices; synthetic 2B scenarios; advice, not filing:
the owner clicks the IMS button themselves.
