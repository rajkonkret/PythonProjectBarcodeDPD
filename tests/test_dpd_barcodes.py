import json
from pathlib import Path

import pytest

from parser_dpd import extract_dpd_tracking_number

CASES_FILE = Path(__file__).parent / "fixtures" / "dpd_barcodes.json"
CASES = json.loads(CASES_FILE.read_text(encoding="utf-8"))

VALID_CASES = [
    pytest.param(item["raw_scan"], item["expected"], id=item["id"])
    for item in CASES["valid"]
]

INVALID_CASES = [
    pytest.param(item["raw_scan"], id=item["id"])
    for item in CASES["invalid"]
]


@pytest.mark.parametrize(("raw_scan", "expected"), VALID_CASES)
def test_extract_valid_dpd_parcel_number(raw_scan: str, expected: str) -> None:
    assert extract_dpd_tracking_number(raw_scan) == expected


@pytest.mark.parametrize("raw_scan", INVALID_CASES)
def test_reject_invalid_scan(raw_scan: str) -> None:
    with pytest.raises(ValueError, match="Nieobsługiwany format kodu DPD"):
        extract_dpd_tracking_number(raw_scan)
