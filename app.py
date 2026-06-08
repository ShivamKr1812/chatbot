from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from chatbot import Chatbot
import os

# Initialize Flask app
app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

# Initialize chatbot instance (will load spaCy model and configure Gemini)
bot = Chatbot()


@app.route('/')
def index():
    """Serve the frontend HTML."""
    return render_template('index.html')


@app.route('/chat', methods=['POST'])
def chat():
    """REST endpoint to get chatbot responses.

    Expects JSON: { "message": "user text" }
    Returns JSON: { "reply": "bot text" }
    """
    data = request.get_json(force=True)
    user_message = data.get('message', '')

    if not user_message:
        return jsonify({'error': 'Empty message'}), 400

    try:
        reply = bot.get_reply(user_message)
        return jsonify({'reply': reply})
    except Exception as e:
        # Return a safe error message rather than exposing internals
        return jsonify({'error': 'Failed to generate response', 'details': str(e)}), 500


if __name__ == '__main__':
    # For development only. Use a WSGI server (gunicorn/uwsgi) for production.
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
