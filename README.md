# N8N Flask Webhook Forwarder

A Flask web application that provides a simple web interface to forward prompts to an n8n webhook.

## Features

- ✅ Simple HTML form interface for entering prompts
- ✅ REST API endpoint that forwards prompts to n8n webhook
- ✅ Environment variable configuration via .env file
- ✅ CORS enabled for cross-origin requests
- ✅ Comprehensive error handling
- ✅ JSON response format
- ✅ Support for both JSON and form-data input
- ✅ Ready for Vercel deployment

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy the example environment file and fill in your values:

```bash
copy .env.example .env
```

Edit `.env` and add your n8n webhook details:

```
N8N_WEBHOOK_URL=https://your-n8n-instance.com/webhook/your-webhook-id
WEBHOOK_TOKEN=your-optional-webhook-token
```

### 3. Run Locally

```bash
python app.py
```

The application will be available at `http://localhost:5000`

## API Endpoints

### GET /
Returns the HTML form interface for entering prompts.

### POST /trigger
Accepts a prompt and forwards it to the configured n8n webhook.

**Request formats:**

JSON:
```json
{
  "prompt": "Your prompt here"
}
```

Form data:
```
prompt=Your prompt here
```

**Response format:**
```json
{
  "success": true,
  "message": "Prompt successfully forwarded to n8n",
  "n8n_response_status": 200,
  "prompt": "Your prompt here"
}
```

## Deployment to Vercel

### 1. Install Vercel CLI

```bash
npm install -g vercel
```

### 2. Deploy

```bash
vercel
```

### 3. Set Environment Variables

After deployment, set your environment variables in the Vercel dashboard:

1. Go to your project in Vercel dashboard
2. Navigate to Settings > Environment Variables
3. Add:
   - `N8N_WEBHOOK_URL`: Your n8n webhook URL
   - `WEBHOOK_TOKEN`: Your optional webhook token

### 4. Redeploy

```bash
vercel --prod
```

## Project Structure

```
.
├── api/
│   └── index.py          # Vercel serverless function
├── templates/
│   └── index.html        # Web form interface
├── app.py               # Local development server
├── requirements.txt     # Python dependencies
├── vercel.json         # Vercel configuration
├── .env.example        # Environment variables template
├── .env                # Your environment variables (not in git)
└── README.md           # This file
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `N8N_WEBHOOK_URL` | Yes | The full URL of your n8n webhook |
| `WEBHOOK_TOKEN` | No | Optional authentication token for the webhook |

## Error Handling

The application includes comprehensive error handling for:

- ❌ Missing or empty prompts
- ❌ Missing n8n webhook URL configuration
- ❌ Network timeouts and connection errors
- ❌ HTTP errors from the n8n webhook
- ❌ Unexpected server errors

All errors are returned in a consistent JSON format:

```json
{
  "success": false,
  "error": "Error description"
}
```