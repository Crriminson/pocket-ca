# Research results

Generated from `results.json` by `backend/scripts/research/write_results_md.py`.
Raw per-call output: `reading_raw.json`. Ground truth: `ground_truth.json`.

## Question

Can a phone photo of a GST invoice be read accurately enough, and matched against
GSTR-2B precisely enough, for a small business to act on the result without a CA?

## 1. Reading accuracy (invoice image → fields)

**Method.** 8 demo invoices, each read 3 times (24 calls) through the production reader: Gemini Vision (production prompt and normaliser). Every field is compared to the value printed on the invoice after normalisation (case, spaces, ₹ and commas, date format).
Input: clean renders of demoData/invoices.html, 840x1000 PNG. Measured 2026-12-06T10:17:20.

| Field | Accuracy |
|---|---|
| Supplier GSTIN | 100% |
| Supplier name | 100% |
| Invoice number | 100% |
| Invoice date | 100% |
| Taxable value | 100% |
| Total tax | 100% |
| HSN codes | 100% |
| **All fields** | **168 / 168 (100%)** |

- Invoices with every field correct: 100% of calls.
- Failed calls: 0.
- Latency per read: median 1.73 s (min 0.97 s, max 9.93 s).
- Models that answered: `gemini-3.5-flash-lite` × 20, `gemini-3.6-flash` × 4. The primary model hit the free-tier rate limit on some calls, and the automatic fallback answered them; no read was lost.

## 2. Detection (fields → GSTR-2B mismatch → IMS action)

**Method.** Input: first successful Gemini Vision read of each invoice (reading_raw.json), matched by core.matcher.match_invoice + core.recommender.recommend against each of the 6 GSTR-2B scenarios in `demoData/`. Three scenarios carry a planted amount in the filename: the ITC that should be flagged.

| Scenario | 2B entries | Flagged | ITC at risk | Planted amount | Result |
|---|---|---|---|---|---|
| `gstr2b-all-blocked.csv` | 4 | 7 / 8 (HSN_MISMATCH 1, MISSING_TRANSACTION 6) | ₹12,810 | — | — |
| `gstr2b-all-clean.csv` | 8 | 0 / 8 (none) | ₹0 | — | — |
| `gstr2b-missing-supplier-2700.csv` | 7 | 1 / 8 (MISSING_TRANSACTION 1) | ₹2,700 | ₹2,700 | exact |
| `gstr2b-only-hsn-2400.csv` | 8 | 1 / 8 (HSN_MISMATCH 1) | ₹2,400 | ₹2,400 | exact |
| `gstr2b-rate-only-720.csv` | 8 | 1 / 8 (RATE_MISMATCH 1) | ₹720 | ₹720 | exact |
| `gstr2b-realistic.csv` | 7 | 3 / 8 (HSN_MISMATCH 1, MISSING_TRANSACTION 1, RATE_MISMATCH 1) | ₹5,820 | — | — |

- Planted amounts found exactly: **3 of 3**.
- False alarms on the all-clean 2B: **0**.
- **Miss found by this study:** in `gstr2b-all-blocked.csv`, Delhi Spice Co. (DSC/26/0198) is reported in GSTR-2B as IGST while the invoice charges CGST + SGST for the same total. The engine compares the total tax, not the tax head, so it matched. The fix (a tax-head check) is on the roadmap.

## Limitations

- **Clean renders, not phone photos.** The invoices were rendered from HTML, so this measures the reader on sharp, straight images. Skewed, low-light or folded photos will do worse; that study is next.
- **Small sample.** 8 invoices, single line item each, one buyer, one state (UP). The accuracy figure is not a population estimate.
- **Synthetic GSTR-2B scenarios** built for the demo, each planting one kind of mismatch. Real 2B files mix many at once.
- **Engine shown here:** Gemini Vision. The offline PaddleOCR engine (`backend/core/ocr.py`) was not part of this measurement.
- **Free-tier API limits** caused fallbacks during the run; a paid tier or the offline engine removes that dependency.
