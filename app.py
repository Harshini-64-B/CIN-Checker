from flask import Flask, render_template, request, jsonify
from validator import validate_identifier
from decoder import decode_cin

app = Flask(__name__)

# when root of the URL is visited, display the content in index.HTML
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/validate", methods=["POST"])
def validate():
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not isinstance(data.get("identifiers"), list):
        return jsonify({
            "error": "Please provide a list of identifiers."
        }), 400

    identifiers = data["identifiers"]

    if not identifiers:
        return jsonify({
            "error": "Please enter at least one CIN or LLPIN."
        }), 400

    results = []

    for identifier in identifiers:

        # Validate the input.
        validation_result = validate_identifier(identifier)

        result = {
            "input": identifier,
            "validation": validation_result
        }

        # Decode only valid CINs.
        if (
            validation_result.get("is_valid") is True
            and validation_result.get("entity_type") == "CIN"
        ):
            result["decoded"] = decode_cin(identifier)

        results.append(result)

    return jsonify({
        "results": results
    })

if __name__ == "__main__":
    app.run(debug=False)
