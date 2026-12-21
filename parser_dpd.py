import re


def extract_dpd_tracking_number(barcode: str) -> str:
    barcode = barcode.strip()

    # Already-extracted DPD tracking number
    if re.fullmatch(r"[0-9]{14}", barcode):
        return barcode

    # DPD Code 128
    if re.fullmatch(r"%[A-Z0-9 ]{7}[0-9]{20}", barcode):
        return barcode[8:22]

    # DPD Aztec
    for rs, gs in (
        ("\x1e", "\x1d"),
        ("0030", "0029"),
    ):
        separator = re.escape(gs)

        pattern = (
            re.escape("[)>" + rs)
            + rf"01{separator}(?:02|03){separator}"
            + rf"[A-Z0-9 -]{{1,9}}{separator}"
            + rf"[0-9]{{3}}{separator}"
            + rf"[A-Z0-9]{{3}}{separator}"
            + rf"(?P<tracking>[0-9]{{14}}){separator}"
            + rf"GEOP{separator}"
        )

        match = re.match(pattern, barcode)

        if match:
            return match.group("tracking")

    raise ValueError("Nieobsługiwany format kodu DPD")