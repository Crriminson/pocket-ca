"""
Build the Aavishkar diagram set as SVG (one shared style from docs/DESIGN_SYSTEM.md).

    python docs/aavishkar/diagrams/build.py

Numbers in results.svg are read from research/results.json; market and
business numbers are from facts.md (assumptions labelled on the figure).
Every viewBox is 1200 units wide; text is >= 30 units so that at >= 420 mm on
the 1 m poster, body text is >= 28 pt.
"""
from __future__ import annotations

import json
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "research" / "results.json"

BLUE, INK, INK2, MUTED, BORDER, BG = "#045EFE", "#0B0B0B", "#444444", "#6B6B6B", "#E5E5E5", "#F4F6FA"
RED, RED_BG, AMBER, AMBER_BG, GREEN, GREEN_BG = "#D32F2F", "#FFF0F0", "#E65100", "#FFF8F0", "#2E7D32", "#F0FFF1"
BLUE_BG = "#EAF1FF"
FONT = "'Segoe UI', 'Nirmala UI', Arial, sans-serif"

STYLE = f"""<style>
 text{{font-family:{FONT};fill:{INK}}}
 .t{{font-size:40px;font-weight:700}} .b{{font-size:32px;fill:{INK2}}}
 .s{{font-size:30px;fill:{MUTED}}} .w{{fill:#fff}} .big{{font-size:96px;font-weight:800}}
 .h{{font-size:54px;font-weight:800}} .m{{font-size:46px;font-weight:800}}
</style>
<defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5"
 orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK2}"/></marker></defs>"""


def svg(h: int, body: str, title: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {h}" '
            f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>'
            f"{STYLE}{body}</svg>\n")


def box(x, y, w, h, title, sub="", fill="#fff", stroke=BORDER, tcls="t", scls="b", r=24):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" '
           f'stroke="{stroke}" stroke-width="3"/>']
    lines = [title] + ([sub] if isinstance(sub, str) and sub else list(sub or []))
    n = len(lines)
    cy = y + h / 2 - (n - 1) * 21
    for i, line in enumerate(lines):
        cls = tcls if i == 0 else scls
        out.append(f'<text x="{x + w / 2}" y="{cy + i * 44 + 12}" text-anchor="middle" '
                   f'class="{cls}">{escape(line)}</text>')
    return "".join(out)


def arrow(x1, y1, x2, y2, color=INK2):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
            f'stroke-width="5" marker-end="url(#a)"/>')


def text(x, y, s, cls="b", anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}" {extra}>{escape(s)}</text>'


# ---------------------------------------------------------------- problem
def problem() -> str:
    b = [box(20, 10, 340, 170, "📄 Paper invoice", ["from supplier"]),
         arrow(370, 95, 430, 95),
         box(440, 10, 340, 170, "GSTR-2B", ["what supplier filed"]),
         arrow(790, 95, 850, 95),
         box(860, 10, 320, 170, "IMS", ["Accept · Reject", "· Pending"], fill=BLUE_BG, stroke=BLUE),
         box(20, 205, 1160, 135, "Mismatch? Owner can't tell why.",
             ["Wrong HSN · wrong rate · supplier never filed"], fill=RED_BG, stroke=RED),
         arrow(600, 345, 600, 385, RED),
         box(160, 390, 880, 130, "ITC lost after 30 Nov (s.16(4))",
             ["or pay a CA ₹500–₹5,000 / month"], fill=RED, stroke=RED, tcls="t w", scls="b w")]
    return svg(530, "".join(b), "The problem: matching invoices to GSTR-2B")


# ---------------------------------------------------------------- journey
def journey() -> str:
    steps = [("📷", "Snap", ["invoice", "photo"]), ("🔍", "Read", ["fields +", "GSTIN check"]),
             ("⚖️", "Match", ["vs GSTR-2B,", "per HSN"]), ("✅", "Act", ["IMS button +", "₹ at stake"]),
             ("💬", "Fix", ["message to", "supplier"])]
    b, w, gap = [], 212, 25
    for i, (icon, t, s) in enumerate(steps):
        x = 10 + i * (w + gap)
        fill, stroke = (BLUE_BG, BLUE) if i == 3 else ("#fff", BORDER)
        b.append(f'<rect x="{x}" y="20" width="{w}" height="330" rx="24" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="3"/>')
        b.append(text(x + w / 2, 120, icon, "big", "middle"))
        b.append(text(x + w / 2, 210, t, "h", "middle"))
        for k, ln in enumerate(s):
            b.append(text(x + w / 2, 268 + k * 38, ln, "s", "middle"))
        if i < len(steps) - 1:
            b.append(arrow(x + w + 2, 185, x + w + gap - 2, 185))
    b.append(text(600, 410, "English · हिंदी · मराठी   |   App or WhatsApp", "t", "middle"))
    return svg(440, "".join(b), "User journey")


# ---------------------------------------------------------------- architecture
def architecture() -> str:
    b = []
    ins = ["📷 Camera", "📄 PDF", "💬 WhatsApp", "📊 GSTR-2B CSV"]
    for i, s in enumerate(ins):
        b.append(box(20, 30 + i * 120, 330, 95, s, fill=BG, r=18))
        b.append(arrow(355, 77 + i * 120, 420, 77 + i * 120 if i < 3 else 77 + i * 120))
    # OCR engines
    b.append(f'<rect x="425" y="30" width="330" height="335" rx="24" fill="{BLUE_BG}" '
             f'stroke="{BLUE}" stroke-width="3"/>')
    b.append(text(590, 85, "Two-engine OCR", "t", "middle", 'style="font-size:36px"'))
    b.append(box(450, 115, 280, 100, "PaddleOCR", ["offline"], r=16))
    b.append(box(450, 240, 280, 100, "Gemini Vision", ["cloud · live demo"], r=16))
    b.append(box(425, 390, 330, 95, "2B parser", fill=BG, r=18))
    b.append(arrow(760, 200, 820, 200))
    b.append(arrow(760, 437, 820, 300))
    b.append(box(825, 30, 355, 140, "Extract + validate", ["GSTIN checksum"], r=18))
    b.append(box(825, 200, 355, 140, "Match per HSN", ["vs GSTR-2B"], r=18, fill=BLUE_BG, stroke=BLUE))
    b.append(arrow(1002, 172, 1002, 198))
    b.append(box(825, 370, 355, 140, "Reason + IMS", ["Accept / Reject / Hold"], r=18))
    b.append(arrow(1002, 342, 1002, 368))
    # outputs
    b.append(arrow(1002, 512, 1002, 560))
    b.append(box(640, 565, 540, 120, "Explain: EN · हिंदी · मराठी", r=18,
                 fill=GREEN_BG, stroke=GREEN))
    b.append(arrow(635, 625, 585, 625))
    b.append(box(20, 565, 560, 120, "📱 App  ·  💬 WhatsApp bot", r=18))
    b.append(box(20, 720, 1160, 105, "Ask a CA: answers retrieved from GST law text (RAG)",
                 r=18, fill=BG))
    return svg(850, "".join(b), "System architecture")


# ---------------------------------------------------------------- market
def market() -> str:
    tiers = [("TAM", "1.49 crore", "normal GST taxpayers (claim ITC)", "GSTN, Jun 2026", 1160, BLUE, "w"),
             ("SAM", "1.14 crore", "owner-run proprietorships", "assumption: 76.9% share", 880, "#3D80FE", "w"),
             ("SOM", "57,000", "users in 3 years", "assumption: 0.5% of SAM", 600, BLUE_BG, "")]
    b, y = [], 20
    for name, val, what, src, w, fill, tc in tiers:
        x = 600 - w / 2
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="165" rx="24" fill="{fill}" '
                 f'stroke="{BLUE}" stroke-width="3"/>')
        b.append(text(600, y + 66, f"{name}  {val}", f"h {tc}", "middle"))
        b.append(text(600, y + 110, what, f"b {tc}", "middle"))
        b.append(text(600, y + 148, src, f"s {tc}", "middle"))
        y += 180
    b.append(text(600, y + 30, "Home market: Maharashtra, 20.6 lakh active taxpayers (GSTN)",
                  "b", "middle"))
    return svg(y + 60, "".join(b), "Market sizing")


# ---------------------------------------------------------------- business
def business() -> str:
    b = [box(20, 10, 370, 230, "Free", ["scans to start", "app + WhatsApp"], r=24),
         box(415, 10, 370, 230, "₹199 / month", ["unlimited scans", "(assumption)"],
             fill=BLUE_BG, stroke=BLUE, tcls="m"),
         box(810, 10, 370, 230, "CA partner", ["one dashboard", "many clients"], r=24),
         box(20, 260, 1160, 140, "vs CA fee ₹500–₹5,000 / month",
             ["At SOM ≈ ₹13.6 crore / year (assumption)"], fill=GREEN_BG, stroke=GREEN)]
    return svg(415, "".join(b), "Business model")


# ---------------------------------------------------------------- moats
def moats() -> str:
    items = [("🔁", "Data loop", "each fix sharpens rules per supplier + HSN"),
             ("⚖️", "Law in the engine", "IMS · s.16(2)(aa) · s.16(4) · s.17(5)"),
             ("🗣️", "Vernacular", "reason → action in हिंदी / मराठी"),
             ("💬", "Distribution", "WhatsApp + CA partners"),
             ("📴", "Offline engine", "PaddleOCR → near-zero cost per scan")]
    b = []
    for i, (icon, t, s) in enumerate(items):
        y = 8 + i * 118
        b.append(f'<rect x="10" y="{y}" width="1180" height="106" rx="22" fill="#fff" '
                 f'stroke="{BORDER}" stroke-width="3"/>')
        b.append(f'<circle cx="80" cy="{y + 53}" r="42" fill="{BLUE_BG}"/>')
        b.append(text(80, y + 70, icon, "t", "middle", 'style="font-size:46px"'))
        b.append(text(150, y + 46, t, "t"))
        b.append(text(150, y + 88, s, "b"))
    return svg(8 + 5 * 118, "".join(b), "Moats")


# ---------------------------------------------------------------- results
def results(chart: bool = True) -> str:
    r = json.loads(RESULTS.read_text(encoding="utf-8"))
    rd, mt = r["reading"], r["matching"]
    fields = len(rd["per_field_accuracy"])
    total = rd["calls"] * fields
    correct = round(rd["field_accuracy_overall"] * total)
    planted = [s for s in mt["scenarios"] if s["expected_amount_in_filename"]]
    exact = sum(round(s["itc_at_risk_total"]) == s["expected_amount_in_filename"] for s in planted)
    clean = next(s for s in mt["scenarios"] if "all-clean" in s["scenario"])

    tiles = [(f"{correct}/{total}", "invoice fields read right"),
             (f"{rd['latency_s']['median']} s", "median read time"),
             (f"{exact}/{len(planted)}", "planted ₹ mismatches found"),
             (str(clean["flagged"]), "false alarms on clean 2B")]
    b = []
    for i, (v, lbl) in enumerate(tiles):
        x, y = 10 + (i % 2) * 595, 5 + (i // 2) * 200
        b.append(f'<rect x="{x}" y="{y}" width="580" height="185" rx="24" fill="{BLUE_BG}"/>')
        b.append(text(x + 40, y + 105, v, "big", extra=f'style="fill:{BLUE}"'))
        b.append(text(x + 40, y + 158, lbl, "b"))

    if not chart:
        b.append(text(10, 448, f"{rd['invoices']} invoices × {rd['runs_per_invoice']} reads · "
                      f"{len(mt['scenarios'])} GSTR-2B test scenarios · clean renders", "s"))
        return svg(470, "".join(b), "Research results")
    # planted vs detected: blue bar = detected, black tick = planted target
    names = {"missing-supplier": "Supplier never filed", "only-hsn": "Wrong HSN",
             "rate-only": "Wrong tax rate"}
    top = 470
    b.append(text(10, top, "ITC flagged vs amount planted in the test 2B", "t"))
    mx = max(s["expected_amount_in_filename"] for s in planted)
    for i, s in enumerate(planted):
        label = next(v for k, v in names.items() if k in s["scenario"])
        y = top + 50 + i * 100
        w = 640 * s["itc_at_risk_total"] / mx
        tx = 370 + 640 * s["expected_amount_in_filename"] / mx
        b.append(text(10, y + 50, label, "b"))
        b.append(f'<rect x="370" y="{y + 14}" width="{w:.1f}" height="50" rx="4" fill="{BLUE}"/>')
        b.append(f'<line x1="{tx:.1f}" y1="{y + 2}" x2="{tx:.1f}" y2="{y + 76}" '
                 f'stroke="{INK}" stroke-width="6"/>')
        b.append(text(min(tx, 1010) + 18, y + 52, f"₹{s['itc_at_risk_total']:,.0f}", "t"))
    y = top + 50 + len(planted) * 100
    b.append(f'<rect x="370" y="{y + 8}" width="34" height="26" rx="4" fill="{BLUE}"/>')
    b.append(text(414, y + 32, "flagged", "s"))
    b.append(f'<line x1="560" y1="{y + 4}" x2="560" y2="{y + 38}" stroke="{INK}" stroke-width="6"/>')
    b.append(text(578, y + 32, "planted", "s"))
    b.append(text(10, y + 90, f"{rd['invoices']} invoices × {rd['runs_per_invoice']} reads · "
                  f"{len(mt['scenarios'])} GSTR-2B scenarios · clean renders", "s"))
    return svg(y + 115, "".join(b), "Research results")


def main() -> None:
    for name, fn in [("problem", problem), ("journey", journey), ("architecture", architecture),
                     ("market", market), ("business", business), ("moats", moats),
                     ("results", results), ("results_tiles", lambda: results(False))]:
        (HERE / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print("wrote", name)


if __name__ == "__main__":
    main()
