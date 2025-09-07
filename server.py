from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/')
def index():
    return jsonify({"message": "Welcome! Use the /reverse endpoint with a 'text' parameter to reverse a string."})

@app.route('/reverse', methods=['GET', 'POST'])
def reverse_string():
    if request.method == 'POST':
        # Ensure the request has a JSON body for POST
        data = request.get_json()
        if not data:
            return jsonify({"error": "POST request must contain a JSON body."}), 400
        text = data.get("text")
    else:  # GET request
        text = request.args.get("text")

    # Validate that the 'text' parameter was provided and is not empty
    if not text:
        return jsonify({"error": "The 'text' parameter is required and cannot be empty."}), 400

    reversed_text = text[::-1]
    return jsonify({"original": text, "reversed": reversed_text})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
