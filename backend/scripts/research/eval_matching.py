"""
Detection by the matching engine on the six GSTR-2B scenarios in demoData/.

Input invoices are what the reader actually produced in the reading run (the
first successful read of each invoice in reading_raw.json), converted with the
same code the WhatsApp pipeline uses. Each is matched against each scenario's
GSTR-2B with core.matcher.match_invoice and core.recommender.recommend.

For scenarios whose filename carries an amount (…-2700.csv), the ITC the engine
flags as at risk is compared to that amount.

Output
    docs/aavishkar/research/results.json   key "matching" (merged in)

Usage
    cd backend
    venv\\Scripts\\python scripts\\research\\eval_matching.py
"""
from __future__ import annotations

import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2]
REPO = BACKEND.parent
DEMO = REPO / "demoData"
RESEARCH = REPO / "docs" / "aavishkar" / "research"
RAW = RESEARCH / "reading_raw.json"
RESULTS = RESEARCH / "results.json"


def _f(v: str) -> float:
    try:
        return float(v.strip()) if v and v.strip() else 0.0
    except ValueError:
        return 0.0


def load_gstr2b(path: Path) -> list:
    """GSTR-2B CSV → unsaved GSTR2BRecord objects, grouped like load_dummy_dataset.py."""
    from models.gstr2b import GSTR2BRecord

    entries: dict[str, dict] = {}
    with open(path, encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            gstin, num = row["GSTIN of Supplier"].strip(), row["Invoice Number"].strip()
            if not gstin or not num:
                continue
            e = entries.setdefault(f"{gstin}|{num}", {
                "supplier_gstin": gstin, "invoice_number": num,
                "invoice_date": datetime.strptime(row["Invoice Date"].strip(), "%d-%m-%Y").date(),
                "supplier_name": row.get("Trade Name", "").strip(),
                "invoice_value": _f(row.get("Invoice Value", "")),
                "taxable_value": _f(row["Taxable Value"]),
                "igst": _f(row["IGST"]), "cgst": _f(row["CGST"]), "sgst": _f(row["SGST"]),
                "place_of_supply": row.get("Place of Supply", "").strip(),
                "reverse_charge": row.get("Reverse Charge", "N").strip(),
                "line_items": [], "hsn_codes": [],
            })
            hsn = row.get("HSN Code", "").strip()
            e["line_items"].append({
                "hsn_code": hsn, "description": row.get("Description", "").strip(),
                "quantity": _f(row.get("Quantity", "")), "unit": row.get("Unit", "").strip(),
                "taxable_value": _f(row.get("Item Taxable Value", "")),
                "tax_rate": _f(row.get("Tax Rate", "")),
                "cgst": _f(row.get("Item CGST", "")), "sgst": _f(row.get("Item SGST", "")),
                "igst": _f(row.get("Item IGST", "")),
            })
            if hsn and hsn not in e["hsn_codes"]:
                e["hsn_codes"].append(hsn)
    return [GSTR2BRecord(**e, total_tax=e["cgst"] + e["sgst"] + e["igst"],
                         ims_status="pending", source_file=path.name)
            for e in entries.values()]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.path.insert(0, str(BACKEND))
    from api.routes.analyze_compat import _normalise_vision
    from api.routes.webhooks import vision_to_extracted
    from core.matcher import match_invoice
    from core.recommender import recommend

    first_read: dict[str, dict] = {}
    for call in json.loads(RAW.read_text(encoding="utf-8")):
        if call["ok"] and call["id"] not in first_read:
            first_read[call["id"]] = call["raw"]
    invoices = {k: vision_to_extracted(_normalise_vision(v)) for k, v in first_read.items()}

    scenarios = []
    for csv_path in sorted(DEMO.glob("gstr2b-*.csv")):
        records = load_gstr2b(csv_path)
        rows = []
        for inv_id, inv in invoices.items():
            m = match_invoice(inv, records)
            v = recommend(m, inv)
            rows.append({"invoice": inv_id, "supplier": inv.supplier_name,
                         "invoice_number": inv.invoice_number,
                         "mismatch": m.mismatch_type.value, "action": v.action,
                         "itc_at_risk": round(m.itc_at_risk, 2)
                         if m.mismatch_type.value != "CLEAN_MATCH" else 0.0,
                         "detail": m.delta_detail})
        flagged = [r for r in rows if r["mismatch"] != "CLEAN_MATCH"]
        expected = re.search(r"-(\d+)\.csv$", csv_path.name)
        # Invoices the scenario's 2B actually lists (the rest are simply not in this 2B)
        in_2b = {(r.supplier_gstin, r.invoice_number) for r in records}
        listed = [r for r in rows if any(r["invoice_number"] == n for _, n in in_2b)]
        flagged_listed = [r for r in listed if r["mismatch"] != "CLEAN_MATCH"]
        s = {
            "scenario": csv_path.name,
            "gstr2b_entries": len(records),
            "invoices_checked": len(rows),
            "flagged": len(flagged),
            "itc_at_risk_total": round(sum(r["itc_at_risk"] for r in flagged), 2),
            "mismatch_counts": {t: sum(r["mismatch"] == t for r in rows)
                                for t in sorted({r["mismatch"] for r in rows})},
            "expected_amount_in_filename": int(expected.group(1)) if expected else None,
            "itc_at_risk_listed_only": round(sum(r["itc_at_risk"] for r in flagged_listed), 2),
            "rows": rows,
        }
        scenarios.append(s)
        print(f"{csv_path.name:38} 2B={len(records)} flagged={len(flagged)}/{len(rows)} "
              f"risk=₹{s['itc_at_risk_total']:,.0f} (listed-only ₹{s['itc_at_risk_listed_only']:,.0f})"
              f" expected={s['expected_amount_in_filename']}  {s['mismatch_counts']}")

    results = json.loads(RESULTS.read_text(encoding="utf-8")) if RESULTS.exists() else {}
    results["matching"] = {
        "measured_at": datetime.now().isoformat(timespec="seconds"),
        "engine": "core.matcher.match_invoice + core.recommender.recommend",
        "input_invoices": "first successful Gemini Vision read of each invoice (reading_raw.json)",
        "scenarios": scenarios,
    }
    RESULTS.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
