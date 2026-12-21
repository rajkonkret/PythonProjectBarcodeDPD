from flask import Flask, jsonify, render_template, request

from providers import PROVIDERS, get_provider

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html", providers=PROVIDERS.values())


@app.post("/api/parse")
def parse_barcode():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not isinstance(payload.get("barcode"), str):
        return jsonify(error="Podaj kod kreskowy jako tekst."), 400

    provider_id = payload.get("provider", "dpd")
    if not isinstance(provider_id, str):
        return jsonify(error="Wybierz prawidłowego dostawcę."), 400
    provider = get_provider(provider_id)
    if provider is None:
        return jsonify(error="Nieobsługiwany dostawca."), 400

    try:
        tracking_number = provider.extract_tracking_number(payload["barcode"])
    except ValueError as error:
        return jsonify(error=str(error)), 400

    return jsonify(tracking_number=tracking_number)


if __name__ == "__main__":
    app.run(debug=True)
