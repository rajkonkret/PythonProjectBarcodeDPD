import pytest

from parser_dpd import extract_dpd_tracking_number


@pytest.mark.parametrize(
    ("raw_scan", "expected"),
    [
        # 28 znaków z prefiksem '%' (Code 128)
        pytest.param("%000055000000012345678101616", "00000012345678", id="28_pl_leading_zeros"),
        pytest.param("%003000101632532948375136616", "01632532948375", id="28_pl_service_136"),
        pytest.param("%008029901632532948382101616", "01632532948382", id="28_pl_service_101"),
        pytest.param("%006000101632532948391101616", "01632532948391", id="28_pl_service_101_alt"),
        pytest.param("%005000109988776655440109616", "09988776655440", id="28_pl_service_109"),
        pytest.param("%007110601632532948375179276", "01632532948375", id="28_de_service_179"),
        pytest.param("%007500105129012345678101250", "05129012345678", id="28_fr"),
        pytest.param("%SW1A1AA05129012345679101826", "05129012345679", id="28_uk_alnum_postcode"),
        pytest.param("%SW1 1AA05129012345681101826", "05129012345681", id="28_uk_postcode_with_space"),
        pytest.param("%001011005129012345680101203", "05129012345680", id="28_cz"),
        pytest.param(" %000055001632532948444101616\r\n", "01632532948444", id="28_whitespace_and_crlf"),
        # Bezpośredni 14-cyfrowy numer przesyłki
        pytest.param("01632532948422", "01632532948422", id="14_direct_digits"),
        pytest.param("\t00000000000001\r\n", "00000000000001", id="14_direct_with_whitespace"),
        # Kod 2D Aztec (znaki sterujące ASCII RS=\x1e, GS=\x1d)
        pytest.param(
            "[)>\x1e01\x1d02\x1d00550\x1d616\x1d101\x1d01632532948375\x1dGEOP\x1dDANE",
            "01632532948375",
            id="aztec_ascii_02",
        ),
        pytest.param(
            "[)>\x1e01\x1d03\x1dSW1A 1AA\x1d826\x1d179\x1d05129012345679\x1dGEOP\x1dDANE",
            "05129012345679",
            id="aztec_ascii_03_uk",
        ),
        # Kod 2D Aztec (tekstowe zamienniki RS=0030, GS=0029)
        pytest.param(
            "[)>003001002902002900550002961600291010029016325329483820029GEOP0029DANE",
            "01632532948382",
            id="aztec_literal_0030_0029",
        ),
    ],
)
def test_extract_valid_dpd_parcel_number(raw_scan: str, expected: str) -> None:
    assert extract_dpd_tracking_number(raw_scan) == expected


@pytest.mark.parametrize(
    "raw_scan",
    [
        pytest.param("0163253294842", id="too_short_13_chars"),
        pytest.param("%0000550000000123456781016160", id="too_long_29_chars"),
        pytest.param("0003000101632532948375136616", id="missing_percent_prefix"),
        pytest.param("%00600010163253294839U101616", id="letter_in_tracking_number"),
        pytest.param("0163253294843Z", id="14_chars_with_letter"),
        pytest.param("5901234123457", id="ean13_product_barcode"),
        pytest.param("016325-2948422", id="14_chars_with_hyphen"),
        pytest.param(
            "[)>\x1e01\x1d02\x1d00550\x1d616\x1d101\x1d01632532948375\x1dINNY\x1dDANE",
            id="aztec_without_geop",
        ),
    ],
)
def test_reject_invalid_scan(raw_scan: str) -> None:
    with pytest.raises(ValueError, match="Nieobsługiwany format kodu DPD"):
        extract_dpd_tracking_number(raw_scan)
