
from flask import Flask, render_template, request, jsonify
from agent import run_currency_agent

app = Flask(__name__)


# Display the webpage
@app.route("/")
def home():
    return render_template("index.html")


# Handle natural-language currency conversion requests
@app.route("/convert", methods=["POST"])
def convert():

    try:
        # Receive the complete request from JavaScript
        data = request.get_json(silent=True) or {}

        user_input = data.get("user_input", "")

        # Validate the request
        if not isinstance(user_input, str) or not user_input.strip():

            return jsonify({
                "success": False,
                "error": "Please enter a currency conversion request."
            }), 400

        # Pass the original sentence directly to the Python agent
        result = run_currency_agent(user_input.strip())

        # Return the agent's result to JavaScript
        if result["success"]:
            return jsonify(result), 200

        return jsonify(result), 400

    except Exception as error:

        return jsonify({
            "success": False,
            "error": f"Something went wrong: {str(error)}"
        }), 500


# Start Flask server
if __name__ == "__main__":
    app.run(debug=False)
