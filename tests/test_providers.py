import unittest

from app import app
from parser_dpd import extract_dpd_tracking_number
from providers import PROVIDERS, get_provider
from providers.base import CarrierProvider
from providers.dpd import DpdProvider


class DpdProviderTests(unittest.TestCase):
    def test_provider_implements_common_contract(self):
        self.assertIsInstance(get_provider("dpd"), CarrierProvider)
        self.assertEqual(DpdProvider.id, "dpd")
        self.assertEqual(DpdProvider.display_name, "DPD")

    def test_extracts_already_parsed_tracking_number(self):
        self.assertEqual(
            DpdProvider().extract_tracking_number(" 13058010599126 "),
            "13058010599126",
        )

    def test_extracts_code_128_tracking_number(self):
        self.assertEqual(
            extract_dpd_tracking_number("%ABCDEFG12345678901234567890"),
            "12345678901234",
        )

    def test_extracts_aztec_tracking_number_with_control_characters(self):
        barcode = (
            "[)>\x1e01\x1d02\x1dABC\x1d123\x1dXYZ\x1d"
            "13058010599126\x1dGEOP\x1d"
        )
        self.assertEqual(DpdProvider().extract_tracking_number(barcode), "13058010599126")

    def test_extracts_aztec_tracking_number_with_escaped_separators(self):
        barcode = (
            "[)>0030010029020029ABC00291230029XYZ0029"
            "130580105991260029GEOP0029"
        )
        self.assertEqual(DpdProvider().extract_tracking_number(barcode), "13058010599126")

    def test_rejects_unsupported_barcode(self):
        with self.assertRaises(ValueError):
            DpdProvider().extract_tracking_number("not-a-dpd-code")


class ProviderApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_provider_choices_are_rendered(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'<option value="dpd">DPD</option>', response.data)

    def test_parse_uses_selected_provider(self):
        response = self.client.post(
            "/api/parse",
            json={"barcode": "13058010599126", "provider": "dpd"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"tracking_number": "13058010599126"})

    def test_unknown_provider_is_rejected(self):
        response = self.client.post(
            "/api/parse",
            json={"barcode": "13058010599126", "provider": "unknown"},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json)

    def test_legacy_api_request_defaults_to_dpd(self):
        response = self.client.post(
            "/api/parse",
            json={"barcode": "13058010599126"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"tracking_number": "13058010599126"})

    def test_api_errors_follow_selected_language(self):
        response = self.client.post(
            "/api/parse",
            json={"barcode": "invalid", "provider": "dpd", "language": "en"},
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json, {"error": "Unsupported DPD barcode format."})

    def test_invalid_request_is_localized(self):
        response = self.client.post("/api/parse", json={"language": "en"})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json, {"error": "Enter the barcode as text."})


if __name__ == "__main__":
    unittest.main()
