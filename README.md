# Facebook Marketing API Webhook Sender

A tool for testing and debugging Facebook Marketing API webhooks. Allows you to send test webhooks to your n8n endpoint to verify workflows before connecting real webhooks from Facebook.

## 🚀 Features

- 📤 Send test webhooks of all types from Facebook Marketing API
- 🔄 Support for webhook arrays (multiple entries and changes)
- 🌐 Web interface for convenient sending
- ⌨️ CLI utility for quick command-line sending
- ✅ Webhook verification (GET requests)
- 📋 Pre-installed examples of all webhook types

## 📋 Supported Webhook Types

- `creative_fatigue` - Creative fatigue
- `ad_recommendations` - Ad recommendations
- `ads_async_creation_request` - Async ad creation request
- `in_process_ad_objects` - In-process ad objects
- `product_set_issue` - Product set issues
- `with_issues_ad_objects` - Ad objects with issues

## 🛠 Installation

### Requirements

- Python 3.8+
- pip or pip3

### Quick Installation

#### Linux / macOS

```bash
# Clone the repository
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>

# Run automated installation
chmod +x setup.sh
./setup.sh
```

#### Windows

```powershell
# Clone the repository
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Manual Installation

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# Linux/macOS:
source venv/bin/activate
# Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## ⚙️ Configuration

### Option 1: Environment Variables (Recommended)

```bash
# Linux/macOS
export WEBHOOK_URL="http://localhost:5678/webhook-test/your-webhook-path"
export VERIFY_TOKEN="your_verify_token_here"

# Windows (PowerShell)
$env:WEBHOOK_URL="http://localhost:5678/webhook-test/your-webhook-path"
$env:VERIFY_TOKEN="your_verify_token_here"
```

### Option 2: Direct Editing

Open `webhook_sender.py` or `send_webhook.py` and change the values:

```python
WEBHOOK_URL = 'http://localhost:5678/webhook-test/your-webhook-path'
VERIFY_TOKEN = 'your_verify_token_here'
```

## 🎯 Usage

### Web Interface

#### Linux / macOS

```bash
# Automatic startup with environment activation
./run.sh
```

#### Windows

```powershell
# Activate virtual environment
.\venv\Scripts\activate

# Start the server
python webhook_sender.py
```

Then open your browser: `http://127.0.0.1:5000`

**Web interface features:**
- Select webhook type from list
- Preview data before sending
- Send single webhooks
- Send webhook arrays (multiple entries and changes)
- Webhook verification (GET requests)

### CLI Utility

```bash
# Activate virtual environment (if not activated)
source venv/bin/activate  # Linux/macOS
# or
.\venv\Scripts\activate   # Windows

# List available webhooks
python send_webhook.py

# Send a specific webhook
python send_webhook.py creative_fatigue
python send_webhook.py ad_recommendations
```

### API Endpoint

You can also use the API for programmatic sending:

```bash
# Send webhook via API
curl -X POST http://localhost:5000/api/send/creative_fatigue

# Send webhook array
curl -X POST http://localhost:5000/api/send/creative_fatigue \
  -H "Content-Type: application/json" \
  -d '{"array_mode": true, "num_entries": 2, "num_changes_per_entry": 2}'
```

## 📊 Data Format

### Single Webhook

```json
{
  "object": "ad_account",
  "entry": [
    {
      "id": "111111111111",
      "time": 1234567890,
      "changes": [
        {
          "field": "creative_fatigue",
          "value": {
            "ad_account_id": "111111111111",
            "adgroup_id": "313213",
            "creative_fatigue_level": "HIGH",
            "creative_fatigue_message": "..."
          }
        }
      ]
    }
  ]
}
```

### Webhook Array

```json
{
  "object": "ad_account",
  "entry": [
    {
      "id": "111111111111",
      "time": 1234567890,
      "changes": [
        {
          "field": "creative_fatigue",
          "value": {...}
        },
        {
          "field": "creative_fatigue",
          "value": {...}
        }
      ]
    },
    {
      "id": "111111111112",
      "time": 1234567891,
      "changes": [
        {
          "field": "creative_fatigue",
          "value": {...}
        }
      ]
    }
  ]
}
```

## 🔗 n8n Integration

### Setting Up Webhook Node in n8n

1. Create a workflow in n8n
2. Add a **Webhook** node
3. Configure parameters:
   - **Path**: `fb-marketing-webhook` (or your path)
   - **HTTP Method**: Select "POST" or configure to accept both GET and POST
   - **Response Mode**: `Respond to Webhook`
4. Copy the webhook URL from n8n
5. Specify this URL in the tool configuration

### Example Workflow

The repository includes an example workflow `Meta Ads Dispatcher.json` that can be imported into n8n.

## 📁 Project Structure

```
meta-webhook-sender/
├── webhook_sender.py          # Main server with web interface
├── send_webhook.py            # CLI utility
├── requirements.txt           # Python dependencies
├── setup.sh                   # Automated installation script (Linux/macOS)
├── run.sh                     # Run script (Linux/macOS)
├── config.example.py          # Configuration example
├── README.md                  # This documentation
│
├── *.json                     # Facebook webhook examples
│   ├── creative_fatigue.json
│   ├── ad_recommendations.json
│   └── ...
│
└── docs/                      # Additional documentation
    ├── ARRAY_WEBHOOK_TESTING.md
    └── WEBHOOK_SETUP_FIX.md
```

## 🔒 Security

⚠️ **Important**: Do not commit files with real URLs and tokens to a public repository!

- Use environment variables for sensitive data
- Add `config.py` to `.gitignore` if you create it
- Check `.gitignore` before committing

## 🐛 Troubleshooting

### "externally-managed-environment" Error

Use a virtual environment (recommended):

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
pip install -r requirements.txt
```

### Webhook Not Receiving POST Requests in n8n

Make sure the n8n webhook node is configured to accept POST requests:
- In webhook node settings, select HTTP Method: POST
- Or enable the "multipleMethods" option

### 404 Error When Sending

Check:
- URL correctness in configuration
- That the workflow in n8n is activated
- That the webhook path matches the path in the URL

## 📝 License

MIT License

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you would like to change.

## 📧 Contact

If you have questions or suggestions, please create an issue in the repository.

---

**Created for testing and debugging Facebook Marketing API webhooks in n8n**
