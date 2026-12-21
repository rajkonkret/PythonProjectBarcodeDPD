from providers.dpd import DpdProvider


def extract_dpd_tracking_number(barcode: str) -> str:
    return DpdProvider().extract_tracking_number(barcode)