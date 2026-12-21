from flask import Flask, jsonify, render_template, request

from providers import PROVIDERS, get_provider

app = Flask(__name__)

MESSAGES = {
    "pl": {
        "invalid_barcode": "Podaj kod kreskowy jako tekst.",
        "invalid_provider": "Wybierz prawidłowego dostawcę.",
        "unsupported_provider": "Nieobsługiwany dostawca.",
        "unsupported_barcode": "Nieobsługiwany format kodu {provider}.",
    },
    "en": {
        "invalid_barcode": "Enter the barcode as text.",
        "invalid_provider": "Choose a valid carrier.",
        "unsupported_provider": "Unsupported carrier.",
        "unsupported_barcode": "Unsupported {provider} barcode format.",
    },
}


def get_language(payload):
    language = payload.get("language") if isinstance(payload, dict) else None
    return language if language in MESSAGES else "pl"


@app.get("/")
def index():
    return render_template("index.html", providers=PROVIDERS.values())


@app.post("/api/parse")
def parse_barcode():
    payload = request.get_json(silent=True)
    language = get_language(payload)
    messages = MESSAGES[language]
    if not isinstance(payload, dict) or not isinstance(payload.get("barcode"), str):
        return jsonify(error=messages["invalid_barcode"]), 400

    provider_id = payload.get("provider", "dpd")
    if not isinstance(provider_id, str):
        return jsonify(error=messages["invalid_provider"]), 400
    provider = get_provider(provider_id)
    if provider is None:
        return jsonify(error=messages["unsupported_provider"]), 400

    try:
        tracking_number = provider.extract_tracking_number(payload["barcode"])
    except ValueError:
        return jsonify(error=messages["unsupported_barcode"].format(provider=provider.display_name)), 400

    return jsonify(tracking_number=tracking_number)


if __name__ == "__main__":
    app.run(debug=True)
