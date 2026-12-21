from flask import Flask, jsonify, render_template, request

from parser_dpd import extract_dpd_tracking_number

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/parse")
def parse_barcode():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not isinstance(payload.get("barcode"), str):
        return jsonify(error="Podaj kod kreskowy jako tekst."), 400

    try:
        tracking_number = extract_dpd_tracking_number(payload["barcode"])
    except ValueError as error:
        return jsonify(error=str(error)), 400

    return jsonify(tracking_number=tracking_number)


if __name__ == "__main__":
    app.run(debug=True)
