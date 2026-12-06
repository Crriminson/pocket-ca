# Fact sheet

Every number on the poster, handout and deck comes from this table or from
`research/results.json`. Our own assumptions are marked **assumption**.
Checked 2026-12-06.

## Market and users

| # | Claim | Value | Source | Publisher | Year | Used on |
|---|---|---|---|---|---|---|
| F1 | Active GST taxpayers (as on 30 Jun 2026) | 1,67,14,646 (≈1.67 crore) | [GST statistics, 9-years report, p.3](https://tutorial.gst.gov.in/offlineutilities/gst_statistics/9YearsReport.pdf) | GSTN | 2026 | poster, handout, deck |
| F2 | Normal (regular) taxpayers: the ones who claim ITC and reconcile GSTR-2B | 1,48,70,332 (≈1.49 crore) | same, p.3 | GSTN | 2026 | market funnel (TAM) |
| F3 | Composition taxpayers (cannot claim ITC, so not our market) | 13,55,180 | same, p.3 | GSTN | 2026 | market funnel note |
| F4 | Proprietorships as share of the active base | 76.9% | same, p.3 | GSTN | 2026 | market funnel (SAM) |
| F5 | Active taxpayers in Maharashtra | 20,58,448 | same, p.5 | GSTN | 2026 | handout (home market) |
| F6 | MSMEs on Udyam Portal + Udyam Assist (as on 17 Dec 2025) | over 7.3 crore | [The Statesman, reporting the MSME Ministry year-end review](https://www.thestatesman.com/business/msme-sector-achieves-key-milestones-in-2025-udyam-registrations-cross-7-3-crore-msme-ministry-1503532923.html) | MoMSME via The Statesman | 2025 | problem (scale of informality) |
| F7 | Typical fee for monthly GST return filing by a CA/provider | ₹500–₹5,000 per month | [IndiaFilings charges](https://www.indiafilings.com/gst-return-filing/charges); [GoNukkad](https://www.gonukkad.com/blog/gst-filling-charges) | vendor price lists | 2026 | business model (price anchor) |
| F8 | WhatsApp is the most used messaging app in India (users: estimates range 530–850 million) | range, no official Meta figure | [Statista](https://www.statista.com/statistics/1146773/whatsapp-users-in-india/) | third-party estimates | 2025 | only as "the channel MSMEs already use", no number on the poster |

## Law and rules

| # | Claim | Source | Used on |
|---|---|---|---|
| L1 | ITC can be claimed only if the supplier has reported the invoice and it appears in the buyer's GSTR-2B: CGST Act s.16(2)(aa), in force 1 Jan 2022 | [CGST Act (CBIC)](https://cbic-gst.gov.in/gst-acts.html); [explainer](https://cleartax.in/s/gst-section-162aa-avail-itc) | problem, rationale |
| L2 | ITC for an invoice must be claimed by 30 November of the following financial year: s.16(4) | [CGST Act (CBIC)](https://cbic-gst.gov.in/gst-acts.html) | early-warning feature |
| L3 | Some credits are blocked outright (e.g. motor vehicles, s.17(5)) | [CGST Act (CBIC)](https://cbic-gst.gov.in/gst-acts.html) | matching rule |
| L4 | Invoice Management System (IMS) live on the GST portal from 1 Oct 2024: the buyer marks each supplier invoice **Accept / Reject / Pending** before GSTR-2B is final | [GSTN advisory on IMS (via MahaGST)](https://www.mahagst.gov.in/public/uploads/gstnadvisory/1760531435_297%20Advisory%20regarding%20IMS%20during%20initial%20phase%20of%20its%20implementation.pdf) | problem, how it works |
| L5 | Calcutta HC (McLeod Russel) upheld s.16(2)(aa) but required a hearing before denying ITC to a bona fide buyer | [KPMG flash news](https://www.in.kpmg.com/taxflashnews/KPMG-Flash-News-Mcleod-Russel.pdf) | Q&A only |

## Literature (rationale)

| # | Work | Point we use |
|---|---|---|
| R1 | [Deloitte India, GST@9 survey (2026)](https://www.deloitte.com/in/en/about/press-room/msmes-back-gst-reforms-call-for-faster-refunds-and-better-working-capital-support-deloitte-India-gst-9-survey.html) | MSMEs name liquidity and ITC/refund friction as top concerns |
| R2 | [Journal of Tax Reform, 2024: blocked credit and unavailable ITC for MSMEs](https://ideas.repec.org/a/aiy/jnljtr/v10y2024i3p572-590.html) | Blocked ITC is a studied MSME burden |
| R3 | [Madras School of Economics WP 229: compliance costs of small businesses](https://mse.ac.in/wp-content/uploads/2022/10/Working-Paper-229.pdf) | Compliance cost weighs more on small firms |

## Our assumptions (labelled on every use)

| # | Assumption | Value | Why |
|---|---|---|---|
| A1 | SAM = normal taxpayers × proprietorship share (assumes the 76.9% share holds for normal taxpayers) | ≈1.14 crore | owner-run firms without an in-house accountant |
| A2 | SOM = 0.5% of SAM in 3 years | ≈57,000 businesses | conservative early adoption |
| A3 | Price | ₹199 per month | well under the ₹500 floor of F7 |
| A4 | Revenue at SOM | ≈₹13.6 crore a year (57,176 × ₹199 × 12) | A2 × A3 |
| A5 | Reading cost per invoice, cloud reader | about ₹0.20 | Google's listed price for Gemini 3.5 Flash-Lite, $0.30 / $2.50 per million input / output tokens ([ai.google.dev pricing](https://ai.google.dev/gemini-api/docs/pricing)), at an assumed 3,000 input and 500 output tokens per invoice ≈ $0.002, at ₹90 to the dollar |
| A6 | Reading cost for a typical month | about ₹10, or 5% of ₹199 | an assumed 50 invoices a month × A5; server and support costs not included; the offline engine lowers it further |

## Competitors (checked 2026-12-06; prices as the vendor shows them)

| # | Product | Reconciles with GSTR-2B | Starts from | Lowest price found | Source |
|---|---|---|---|---|---|
| C1 | TallyPrime | yes, auto-reconciles GSTR-2A/2B | entries in its own books | plans from ₹750 a month + GST | [tallysolutions.com/upgrade](https://tallysolutions.com/upgrade/) (search listing; page refuses automated reads); [Tally GST software](https://tallysolutions.com/gst-software/) |
| C2 | Zoho Books | yes, from the Standard plan (third-party guide) | entries in its own books | Standard ₹749 a month billed annually, excl. taxes | [zoho.com/in/books/pricing](https://www.zoho.com/in/books/pricing/); [Patron Accounting guide](https://www.patronaccounting.com/blog/zoho-books-pricing-india-2026) |
| C3 | myBillBook | yes, "Automatically match your purchases with GSTR-2B" | its own purchase bills | Plus ₹3,490 a year (≈ ₹291 a month); plan with reconciliation not stated | [mybillbook.in/pricing-plans](https://mybillbook.in/pricing-plans); [reconciliation page](https://mybillbook.in/s/gst-reconciliation-software/) |
| C4 | ClearTax (Clear GST) | yes | uploaded purchase register | price on request | [ClearTax reconciliation page](https://cleartax.in/s/gst-reconciliation-software/) (page now gone); [SoftwareSuggest listing](https://www.softwaresuggest.com/cleartax/pricing) |
| C5 | A chartered accountant | yes, done by hand | the owner's papers | ₹500–₹5,000 a month | F7 |

None of C1 to C4 says on these pages that it explains a mismatch in Hindi or Marathi or
starts from a photo of the paper invoice. We say "not found on their product pages", never "they cannot".

## Our measurements

Everything else (accuracy, latency, detection) comes from
[`research/RESULTS.md`](research/RESULTS.md) and `research/results.json`.
PaddleOCR: implemented in `backend/core/ocr.py`; the only figure we quote is
the internal measurement "40 s → 24 s on CPU after downscaling" from its code notes.
