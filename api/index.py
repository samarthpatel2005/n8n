from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os
import logging

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get configuration from environment variables (Vercel will load these automatically)
N8N_WEBHOOK_URL = os.getenv('N8N_WEBHOOK_URL')

# HTML template as string (since template folder might not work in serverless)
HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>N8N Prompt Forwarder</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        
        .container {
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        
        h1 {
            color: #333;
            text-align: center;
            margin-bottom: 30px;
        }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        label {
            display: block;
            margin-bottom: 8px;
            font-weight: 600;
            color: #555;
        }
        
        textarea {
            width: 100%;
            min-height: 120px;
            padding: 12px;
            border: 2px solid #ddd;
            border-radius: 6px;
            font-size: 16px;
            font-family: inherit;
            resize: vertical;
            box-sizing: border-box;
        }
        
        textarea:focus {
            outline: none;
            border-color: #007bff;
            box-shadow: 0 0 0 3px rgba(0,123,255,0.1);
        }
        
        button {
            background-color: #007bff;
            color: white;
            padding: 12px 30px;
            border: none;
            border-radius: 6px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: background-color 0.2s;
            width: 100%;
        }
        
        button:hover {
            background-color: #0056b3;
        }
        
        button:disabled {
            background-color: #ccc;
            cursor: not-allowed;
        }
        
        .loading {
            display: none;
            text-align: center;
            color: #666;
            margin-top: 20px;
        }
        
        .result {
            margin-top: 20px;
            padding: 15px;
            border-radius: 6px;
            display: none;
        }
        
        .result.success {
            background-color: #d4edda;
            border: 1px solid #c3e6cb;
            color: #155724;
        }
        
        .result.error {
            background-color: #f8d7da;
            border: 1px solid #f5c6cb;
            color: #721c24;
        }
        
        .result pre {
            background-color: rgba(0,0,0,0.05);
            padding: 10px;
            border-radius: 4px;
            margin-top: 10px;
            white-space: pre-wrap;
            word-wrap: break-word;
            font-size: 14px;
        }
        
        .example {
            background-color: #e7f3ff;
            padding: 15px;
            border-radius: 6px;
            margin-bottom: 20px;
            border-left: 4px solid #007bff;
        }
        
        .example h3 {
            margin-top: 0;
            color: #0056b3;
        }
        
        .example p {
            margin-bottom: 5px;
            color: #666;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 N8N Prompt Forwarder</h1>
        
        <div class="example">
            <h3>💡 Example Prompts</h3>
            <p><strong>Try:</strong> "Food delivery app"</p>
            <p><strong>Or:</strong> "Build a todo list with React"</p>
            <p><strong>Or:</strong> "Create a REST API for user management"</p>
        </div>
        
        <form id="promptForm">
            <div class="form-group">
                <label for="prompt">Enter your prompt:</label>
                <textarea 
                    id="prompt" 
                    name="prompt" 
                    placeholder="Describe what you want to build or create..."
                    required
                ></textarea>
            </div>
            
            <button type="submit" id="submitBtn">
                Send to N8N Webhook
            </button>
        </form>
        
        <div class="loading" id="loading">
            <p>🔄 Forwarding your prompt to N8N...</p>
        </div>
        
        <div class="result" id="result">
            <h3 id="resultTitle"></h3>
            <p id="resultMessage"></p>
            <pre id="resultData"></pre>
        </div>
    </div>

    <script>
        document.getElementById('promptForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const promptTextarea = document.getElementById('prompt');
            const submitBtn = document.getElementById('submitBtn');
            const loading = document.getElementById('loading');
            const result = document.getElementById('result');
            const resultTitle = document.getElementById('resultTitle');
            const resultMessage = document.getElementById('resultMessage');
            const resultData = document.getElementById('resultData');
            
            const prompt = promptTextarea.value.trim();
            
            if (!prompt) {
                alert('Please enter a prompt');
                return;
            }
            
            // Show loading state
            submitBtn.disabled = true;
            submitBtn.textContent = 'Sending...';
            loading.style.display = 'block';
            result.style.display = 'none';
            
            try {
                const response = await fetch('/trigger', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        prompt: prompt
                    })
                });
                
                const data = await response.json();
                
                // Hide loading
                loading.style.display = 'none';
                
                // Show result
                result.style.display = 'block';
                
                if (data.success) {
                    result.className = 'result success';
                    resultTitle.textContent = '✅ Success!';
                    resultMessage.textContent = data.message || 'Prompt successfully forwarded to N8N';
                } else {
                    result.className = 'result error';
                    resultTitle.textContent = '❌ Error';
                    resultMessage.textContent = data.error || 'An error occurred';
                }
                
                // Show the full response data
                resultData.textContent = JSON.stringify(data, null, 2);
                
            } catch (error) {
                // Hide loading
                loading.style.display = 'none';
                
                // Show error
                result.style.display = 'block';
                result.className = 'result error';
                resultTitle.textContent = '❌ Network Error';
                resultMessage.textContent = 'Failed to connect to the server';
                resultData.textContent = JSON.stringify({
                    error: error.message,
                    timestamp: new Date().toISOString()
                }, null, 2);
            } finally {
                // Reset button
                submitBtn.disabled = false;
                submitBtn.textContent = 'Send to N8N Webhook';
            }
        });
        
        // Auto-resize textarea
        document.getElementById('prompt').addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = this.scrollHeight + 'px';
        });
    </script>
</body>
</html>'''

@app.route('/')
def index():
    """Serve the HTML form for prompt input"""
    return HTML_TEMPLATE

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

# This Flask app will be automatically handled by Vercel