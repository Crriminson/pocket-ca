"""
Reading accuracy of the live invoice reader (Gemini Vision, the same prompt and
normaliser the app and WhatsApp bot use) on the rendered demo invoices.

Each invoice PNG is read RUNS times. Every field is compared to the ground
truth after normalisation. Latency and the model that answered are recorded.

Output
    docs/aavishkar/research/reading_raw.json   every call, raw + normalised
    docs/aavishkar/research/results.json       key "reading" (merged in)

Usage
    cd backend
    venv\\Scripts\\python scripts\\research\\eval_reading.py
"""
from __future__ import annotations

import json
import re
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2]
REPO = BACKEND.parent
PNG_DIR = REPO / "docs" / "aavishkar" / "out" / "invoices"
RESEARCH = REPO / "docs" / "aavishkar" / "research"
TRUTH = RESEARCH / "ground_truth.json"
RAW = RESEARCH / "reading_raw.json"
RESULTS = RESEARCH / "results.json"
RUNS = 3

FIELDS = ["supplier_gstin", "supplier_name", "invoice_number", "invoice_date",
          "taxable_value", "total_tax", "hsn_codes"]
_AMOUNTS = {"taxable_value", "total_tax"}


def normalise_field(name: str, value) -> str:
    """Canonical string form of a field, so formatting differences don't count as errors."""
    if name == "hsn_codes":
        codes = {re.sub(r"\D", "", str(c)) for c in (value or [])}
        return ",".join(sorted(c for c in codes if c))
    if name in _AMOUNTS:
        try:
            return str(int(round(float(re.sub(r"[^\d.\-]", "", str(value)) or 0))))
        except ValueError:
            return ""
    text = str(value or "").strip()
    if name == "invoice_date":
        m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", text)
        if m:
            y, mo, d = m.groups()
        else:
            m = re.fullmatch(r"(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})", text)
            if not m:
                return text
            d, mo, y = m.groups()
        return f"{int(d):02d}-{int(mo):02d}-{y}"
    if name == "supplier_name":
        return re.sub(r"\s+", " ", text).upper()
    return re.sub(r"\s+", "", text).upper()


def _from_app_shape(data: dict) -> dict:
    """Map the app's ExtractedInvoiceData shape onto the ground-truth field names."""
    return {
        "supplier_gstin": data["supplierGSTIN"],
        "supplier_name": data["supplierName"],
        "invoice_number": data["invoiceNumber"],
        "invoice_date": data["invoiceDate"],
        "taxable_value": data["taxableValue"],
        "total_tax": data["totalTax"],
        "hsn_codes": [it["hsnCode"] for it in data["items"]],
    }


def read_once(png: Path) -> dict:
    """One call through the production path; returns fields, latency and model."""
    from google.genai import types

    from api.routes.analyze_compat import _VISION_PROMPT, _normalise_vision
    from core import gemini

    contents = [types.Part.from_bytes(data=png.read_bytes(), mime_type="image/png"),
                _VISION_PROMPT]
    start = time.perf_counter()
    try:
        resp = gemini._generate(contents, json_mode=True)
        raw = json.loads(gemini._strip_fences(resp.text or ""))
        latency = time.perf_counter() - start
        return {"ok": True, "latency_s": round(latency, 2),
                "model": getattr(resp, "model_version", None) or gemini.MODEL,
                "fields": _from_app_shape(_normalise_vision(raw)), "raw": raw}
    except Exception as exc:  # noqa: BLE001 — a failed read is a result, not a crash
        return {"ok": False, "latency_s": round(time.perf_counter() - start, 2),
                "model": None, "error": str(exc)[:200]}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.path.insert(0, str(BACKEND))
    from dotenv import load_dotenv
    load_dotenv(BACKEND / ".env")

    truth = json.loads(TRUTH.read_text(encoding="utf-8"))
    if "--from-raw" in sys.argv:  # re-summarise the last run without new API calls
        calls = json.loads(RAW.read_text(encoding="utf-8"))
        truth = []
    else:
        calls = []
    for inv in truth:
        png = PNG_DIR / f"{inv['id']}.png"
        for run in range(1, RUNS + 1):
            call = read_once(png)
            call.update(id=inv["id"], run=run,
                        measured_at=datetime.now().isoformat(timespec="seconds"))
            if call["ok"]:
                call["match"] = {
                    f: normalise_field(f, call["fields"][f]) == normalise_field(f, inv[f])
                    for f in FIELDS}
                wrong = [f for f, ok in call["match"].items() if not ok]
            else:
                wrong = ["(call failed)"]
            print(f"{inv['id']} run {run}: {call['latency_s']:>5}s "
                  f"{call.get('model')} wrong={wrong}")
            calls.append(call)

    ok = [c for c in calls if c["ok"]]
    per_field = {f: round(sum(c["match"][f] for c in ok) / len(calls), 4) for f in FIELDS}
    all_fields = sum(all(c["match"].values()) for c in ok) / len(calls)
    lat = sorted(c["latency_s"] for c in ok)
    models = sorted({c["model"] for c in ok})
    model_calls = {m: sum(c["model"] == m for c in ok) for m in models}
    n_invoices = len({c["id"] for c in calls})
    reading = {
        "engine": "Gemini Vision (production prompt and normaliser)",
        "models": models,
        "calls_per_model": model_calls,
        "invoices": n_invoices, "runs_per_invoice": RUNS, "calls": len(calls),
        "failed_calls": len(calls) - len(ok),
        "per_field_accuracy": per_field,
        "field_accuracy_overall": round(
            sum(sum(c["match"].values()) for c in ok) / (len(calls) * len(FIELDS)), 4),
        "invoice_all_fields_correct": round(all_fields, 4),
        "latency_s": {"median": round(statistics.median(lat), 2), "min": lat[0], "max": lat[-1]}
        if lat else None,
        "input": "clean renders of demoData/invoices.html, 840x1000 PNG",
        "measured_at": calls[0].get("measured_at", datetime.now().isoformat(timespec="seconds")),
    }
    if truth:
        RAW.write_text(json.dumps(calls, indent=2, ensure_ascii=False), encoding="utf-8")
    results = json.loads(RESULTS.read_text(encoding="utf-8")) if RESULTS.exists() else {}
    results["reading"] = reading
    RESULTS.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(reading, indent=2))


if __name__ == "__main__":
    main()
