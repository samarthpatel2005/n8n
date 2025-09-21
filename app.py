from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import requests
import os
from dotenv import load_dotenv
import logging

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get configuration from environment variables
N8N_WEBHOOK_URL = os.getenv('N8N_WEBHOOK_URL')

@app.route('/')
def index():
    """Serve the HTML form for prompt input"""
    return render_template('index.html')

@app.route('/trigger', methods=['POST'])
def trigger_webhook():
    """
    Accept JSON {"prompt":"..."} or form-data, validate it,
    and forward the prompt to the n8n webhook
    """
    try:
        # Check if N8N_WEBHOOK_URL is configured
        if not N8N_WEBHOOK_URL:
            return jsonify({
                'success': False,
                'error': 'N8N_WEBHOOK_URL not configured'
            }), 500

        # Get prompt from request (support both JSON and form data)
        prompt = None
        if request.is_json:
            data = request.get_json()
            prompt = data.get('prompt') if data else None
        else:
            prompt = request.form.get('prompt')

        # Validate prompt
        if not prompt or prompt.strip() == '':
            return jsonify({
                'success': False,
                'error': 'Prompt is required and cannot be empty'
            }), 400

        # Prepare headers for n8n webhook request
        headers = {
            'Content-Type': 'application/json'
        }

        # Prepare payload for n8n webhook
        payload = {
            'prompt': prompt.strip()
        }

        logger.info(f"Forwarding prompt to n8n webhook: {prompt[:50]}...")

        # Send request to n8n webhook
        response = requests.post(
            N8N_WEBHOOK_URL,
            json=payload,
            headers=headers,
            timeout=30  # 30 second timeout
        )

        # Check if the request was successful
        response.raise_for_status()

        logger.info(f"Successfully forwarded prompt to n8n. Status: {response.status_code}")

        return jsonify({
            'success': True,
            'message': 'Prompt successfully forwarded to n8n',
            'n8n_response_status': response.status_code,
            'prompt': prompt
        })

    except requests.exceptions.Timeout:
        logger.error("Request to n8n webhook timed out")
        return jsonify({
            'success': False,
            'error': 'Request to n8n webhook timed out'
        }), 504

    except requests.exceptions.ConnectionError:
        logger.error("Failed to connect to n8n webhook")
        return jsonify({
            'success': False,
            'error': 'Failed to connect to n8n webhook'
        }), 503

    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP error from n8n webhook: {e}")
        return jsonify({
            'success': False,
            'error': f'n8n webhook returned error: {e.response.status_code}'
        }), 502

    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'An unexpected error occurred'
        }), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({
        'success': False,
        'error': 'Method not allowed'
    }), 405

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)