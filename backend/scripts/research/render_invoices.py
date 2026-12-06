"""
Render each demo invoice in demoData/invoices.html to its own PNG and record
its ground truth (the values printed on it).

Output
    docs/aavishkar/out/invoices/inv_<n>.png        (gitignored)
    docs/aavishkar/research/ground_truth.json

Usage
    cd backend
    venv\\Scripts\\python scripts\\research\\render_invoices.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SOURCE = REPO / "demoData" / "invoices.html"
OUT_DIR = REPO / "docs" / "aavishkar" / "out" / "invoices"
TRUTH = REPO / "docs" / "aavishkar" / "research" / "ground_truth.json"
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")


def edge_screenshot(url: str, png: Path, width: int, height: int) -> None:
    """Screenshot a page with headless Edge.

    A separate profile dir is required: without it, headless Edge hands the
    job to an already-open Edge window and writes nothing.
    """
    profile = Path(tempfile.gettempdir()) / "pocketca-edge-headless"
    subprocess.run(
        [str(EDGE), "--headless=new", "--disable-gpu", "--hide-scrollbars",
         f"--user-data-dir={profile}", f"--screenshot={png}",
         f"--window-size={width},{height}", url],
        check=True, capture_output=True, timeout=90,
    )
    # msedge.exe can return before its child process has written the file.
    for _ in range(60):
        if png.exists() and png.stat().st_size > 0:
            time.sleep(0.5)  # let the write finish
            return
        time.sleep(0.5)
    raise RuntimeError(f"Edge wrote no screenshot for {url}")


def _amount(text: str) -> float:
    return float(re.sub(r"[^\d.]", "", text) or 0)


def parse_invoices(html: str) -> tuple[str, list[dict]]:
    """Return (the page's <style> block, one dict per invoice: html + ground truth)."""
    style = re.search(r"<style>.*?</style>", html, re.S).group(0)
    blocks = re.split(r"<!-- INV-\d+: [^>]*-->", html)[1:]
    invoices = []
    for n, block in enumerate(blocks, start=1):
        block = block[: block.rfind("</div>") + 6] if "</body>" in block else block
        cell = lambda label: re.search(  # noqa: E731
            rf"<td>{label}[^<]*</td><td>(?:<b>)?([^<]+)", block)
        tax = sum(_amount(m) for m in re.findall(
            r"<td>(?:CGST|SGST|IGST)[^<]*</td><td>([^<]+)", block))
        rows = re.findall(r"<tr><td>\d+</td><td[^>]*>[^<]*</td><td>(\d+)</td>", block)
        invoices.append({
            "id": f"inv_{n}",
            "html": block,
            "truth": {
                "supplier_name": re.search(r"<h1>([^<]+)</h1>", block).group(1).strip(),
                "supplier_gstin": re.search(r"GSTIN: (\w{15})", block).group(1),
                "invoice_number": re.search(
                    r'inv-label">Invoice</div>\s*<div>([^<]+)</div>', block).group(1).strip(),
                "invoice_date": re.search(r"Date: (\d{2}-\d{2}-\d{4})", block).group(1),
                "taxable_value": _amount(cell("Taxable Value").group(1)),
                "total_tax": tax,
                "hsn_codes": sorted(set(rows)),
            },
        })
    return style, invoices


def render(style: str, inv: dict) -> Path:
    page = OUT_DIR / f"{inv['id']}.html"
    png = OUT_DIR / f"{inv['id']}.png"
    page.write_text(
        f"<!DOCTYPE html><html><head><meta charset='utf-8'>{style}"
        "<style>body{background:#fff;padding:16px;margin:0}</style></head>"
        f"<body>{inv['html']}</body></html>",
        encoding="utf-8",
    )
    edge_screenshot(page.as_uri(), png, 840, 1000)
    page.unlink()
    return png


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    TRUTH.parent.mkdir(parents=True, exist_ok=True)
    style, invoices = parse_invoices(SOURCE.read_text(encoding="utf-8"))
    for inv in invoices:
        png = render(style, inv)
        print(f"{inv['id']}: {png.name} {png.stat().st_size // 1024} KB  {inv['truth']}")
    TRUTH.write_text(json.dumps(
        [{"id": i["id"], **i["truth"]} for i in invoices], indent=2, ensure_ascii=False),
        encoding="utf-8")
    print(f"ground truth: {TRUTH} ({len(invoices)} invoices)")


if __name__ == "__main__":
    main()
