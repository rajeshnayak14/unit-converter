import os
import sys

# Ensure the sibling conversions module is importable whether the app is
# launched with `flask run` (backend/ on sys.path) or imported by tests
# (repository root on sys.path).
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from decimal import Decimal, InvalidOperation

from flask import Flask, jsonify, request

from conversions import UNITS, absolute_zero, convert_value, round_half_up, to_json_number

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.normpath(os.path.join(BASE_DIR, "..", "frontend"))

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")


@app.route("/")
def index():
    return app.send_static_file("index.html")


@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/api/convert")
def convert():
    category = request.args.get("category")
    from_unit = request.args.get("from")
    to_unit = request.args.get("to")
    value_raw = request.args.get("value")

    if category is None or from_unit is None or to_unit is None or value_raw is None:
        return (
            jsonify({"error": "missing required parameter(s): category, from, to, value"}),
            400,
        )

    # Parameter values are case-sensitive lowercase only.
    if category not in UNITS:
        return jsonify({"error": "unknown category: %s" % category}), 400

    units = UNITS[category]
    if from_unit not in units:
        return jsonify({"error": "unknown unit: %s" % from_unit}), 400
    if to_unit not in units:
        return jsonify({"error": "unknown unit: %s" % to_unit}), 400

    if value_raw == "":
        return jsonify({"error": "value is required"}), 400

    try:
        value = Decimal(value_raw)
    except InvalidOperation:
        return jsonify({"error": "enter a number"}), 400

    if not value.is_finite():
        return jsonify({"error": "enter a number"}), 400

    # Only the input temperature value is checked against absolute zero.
    if category == "temperature":
        threshold = absolute_zero("temperature", from_unit)
        if value < threshold:
            return jsonify({"error": "below absolute zero"}), 400

    result = round_half_up(convert_value(value, category, from_unit, to_unit))

    return (
        jsonify(
            {
                "value": to_json_number(value),
                "from": from_unit,
                "to": to_unit,
                "result": to_json_number(result),
            }
        ),
        200,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
