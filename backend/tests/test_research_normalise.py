"""Field normalisation used by the Aavishkar reading-accuracy evaluation."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research"))

from eval_reading import normalise_field  # noqa: E402


def test_gstin_is_uppercased_and_stripped():
    assert normalise_field("supplier_gstin", " 09aaacr5055k1z7 ") == "09AAACR5055K1Z7"


def test_amount_drops_commas_rupee_and_decimals():
    assert normalise_field("taxable_value", "48,000.00") == "48000"
    assert normalise_field("total_tax", "₹2,400") == "2400"
    assert normalise_field("taxable_value", 48000.4) == "48000"


def test_iso_date_becomes_dd_mm_yyyy():
    assert normalise_field("invoice_date", "2026-05-08") == "08-05-2026"
    assert normalise_field("invoice_date", "08-05-2026") == "08-05-2026"
    assert normalise_field("invoice_date", "08/05/2026") == "08-05-2026"


def test_invoice_number_ignores_case_and_spaces():
    assert normalise_field("invoice_number", " rt/2026/0547 ") == "RT/2026/0547"


def test_hsn_list_is_sorted_set_of_digits():
    assert normalise_field("hsn_codes", ["1006 ", "1905", "1006"]) == "1006,1905"
