"""
Render docs/aavishkar/research/RESULTS.md from results.json, so every number in
it comes from a measured run. Prose that isn't a number lives here.

Usage
    cd backend
    venv\\Scripts\\python scripts\\research\\write_results_md.py
"""
from __future__ import annotations

import json
from pathlib import Path

RESEARCH = Path(__file__).resolve().parents[3] / "docs" / "aavishkar" / "research"
FIELD_LABELS = {
    "supplier_gstin": "Supplier GSTIN", "supplier_name": "Supplier name",
    "invoice_number": "Invoice number", "invoice_date": "Invoice date",
    "taxable_value": "Taxable value", "total_tax": "Total tax", "hsn_codes": "HSN codes",
}


def pct(x: float) -> str:
    return f"{x * 100:.0f}%"


def main() -> None:
    r = json.loads((RESEARCH / "results.json").read_text(encoding="utf-8"))
    rd, mt = r["reading"], r["matching"]
    fields = len(rd["per_field_accuracy"])
    correct = round(rd["field_accuracy_overall"] * rd["calls"] * fields)
    lines = [
        "# Research results",
        "",
        "Generated from `results.json` by `backend/scripts/research/write_results_md.py`.",
        "Raw per-call output: `reading_raw.json`. Ground truth: `ground_truth.json`.",
        "",
        "## Question",
        "",
        "Can a phone photo of a GST invoice be read accurately enough, and matched against",
        "GSTR-2B precisely enough, for a small business to act on the result without a CA?",
        "",
        "## 1. Reading accuracy (invoice image → fields)",
        "",
        f"**Method.** {rd['invoices']} demo invoices, each read {rd['runs_per_invoice']} times "
        f"({rd['calls']} calls) through the production reader: {rd['engine']}. "
        f"Every field is compared to the value printed on the invoice after normalisation "
        "(case, spaces, ₹ and commas, date format).",
        f"Input: {rd['input']}. Measured {rd['measured_at']}.",
        "",
        "| Field | Accuracy |",
        "|---|---|",
        *[f"| {FIELD_LABELS[f]} | {pct(v)} |" for f, v in rd["per_field_accuracy"].items()],
        f"| **All fields** | **{correct} / {rd['calls'] * fields} ({pct(rd['field_accuracy_overall'])})** |",
        "",
        f"- Invoices with every field correct: {pct(rd['invoice_all_fields_correct'])} of calls.",
        f"- Failed calls: {rd['failed_calls']}.",
        f"- Latency per read: median {rd['latency_s']['median']} s "
        f"(min {rd['latency_s']['min']} s, max {rd['latency_s']['max']} s).",
        "- Models that answered: " + ", ".join(
            f"`{m}` × {n}" for m, n in rd["calls_per_model"].items())
        + ". The primary model hit the free-tier rate limit on some calls, and the "
        "automatic fallback answered them; no read was lost.",
        "",
        "## 2. Detection (fields → GSTR-2B mismatch → IMS action)",
        "",
        f"**Method.** Input: {mt['input_invoices']}, matched by {mt['engine']} against each of the "
        f"{len(mt['scenarios'])} GSTR-2B scenarios in `demoData/`. Three scenarios carry a "
        "planted amount in the filename: the ITC that should be flagged.",
        "",
        "| Scenario | 2B entries | Flagged | ITC at risk | Planted amount | Result |",
        "|---|---|---|---|---|---|",
    ]
    for s in mt["scenarios"]:
        exp = s["expected_amount_in_filename"]
        verdict = ("—" if exp is None else
                   "exact" if round(s["itc_at_risk_total"]) == exp else "differs")
        types = ", ".join(f"{k} {v}" for k, v in s["mismatch_counts"].items()
                          if k != "CLEAN_MATCH") or "none"
        lines.append(f"| `{s['scenario']}` | {s['gstr2b_entries']} | "
                     f"{s['flagged']} / {s['invoices_checked']} ({types}) | "
                     f"₹{s['itc_at_risk_total']:,.0f} | "
                     f"{'—' if exp is None else f'₹{exp:,}'} | {verdict} |")

    planted = [s for s in mt["scenarios"] if s["expected_amount_in_filename"]]
    exact = sum(round(s["itc_at_risk_total"]) == s["expected_amount_in_filename"] for s in planted)
    clean = next(s for s in mt["scenarios"] if "all-clean" in s["scenario"])
    misses = [(s["scenario"], row) for s in mt["scenarios"] for row in s["rows"]
              if "all-blocked" in s["scenario"] and row["mismatch"] == "CLEAN_MATCH"]
    lines += [
        "",
        f"- Planted amounts found exactly: **{exact} of {len(planted)}**.",
        f"- False alarms on the all-clean 2B: **{clean['flagged']}**.",
    ]
    for scen, row in misses:
        lines.append(
            f"- **Miss found by this study:** in `{scen}`, {row['supplier']} "
            f"({row['invoice_number']}) is reported in GSTR-2B as IGST while the invoice "
            "charges CGST + SGST for the same total. The engine compares the total tax, "
            "not the tax head, so it matched. The fix (a tax-head check) is on the roadmap.")
    lines += [
        "",
        "## Limitations",
        "",
        "- **Clean renders, not phone photos.** The invoices were rendered from HTML, so "
        "this measures the reader on sharp, straight images. Skewed, low-light or folded "
        "photos will do worse; that study is next.",
        f"- **Small sample.** {rd['invoices']} invoices, single line item each, one buyer, "
        "one state (UP). The accuracy figure is not a population estimate.",
        "- **Synthetic GSTR-2B scenarios** built for the demo, each planting one kind of "
        "mismatch. Real 2B files mix many at once.",
        "- **Engine shown here:** Gemini Vision. The offline PaddleOCR engine "
        "(`backend/core/ocr.py`) was not part of this measurement.",
        "- **Free-tier API limits** caused fallbacks during the run; a paid tier or "
        "the offline engine removes that dependency.",
        "",
    ]
    (RESEARCH / "RESULTS.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {RESEARCH / 'RESULTS.md'}")


if __name__ == "__main__":
    main()
