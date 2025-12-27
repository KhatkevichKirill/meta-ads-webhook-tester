#!/usr/bin/env python3
"""
Facebook Marketing Webhook Sender
Service for sending test webhooks from Facebook Marketing API
"""

import json
import os
import random
import time
import requests
from flask import Flask, request, jsonify, render_template_string
from pathlib import Path

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key-for-webhook-sender'
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0  # Disable caching for development

# Configuration
# Can be overridden via environment variables
WEBHOOK_URL = os.getenv('WEBHOOK_URL', 'http://localhost:5678/webhook-test/your-webhook-path')
VERIFY_TOKEN = os.getenv('VERIFY_TOKEN', 'your_verify_token_here')
WEBHOOK_DIR = Path(__file__).parent

# Load all webhook examples
def load_webhook_examples():
    """Loads all webhook examples from the directory"""
    webhooks = {}
    webhook_files = [
        "ad_recommendations.json",
        "ads_async_creation_request.json",
        "creative_fatigue.json",
        "in_process_ad_objects.json",
        "product_set_issue.json",
        "with_issues_ad_objects.json"
    ]
    
    for filename in webhook_files:
        filepath = WEBHOOK_DIR / filename
        if filepath.exists():
            with open(filepath, 'r', encoding='utf-8') as f:
                webhook_name = filename.replace('.json', '')
                webhooks[webhook_name] = json.load(f)
    
    return webhooks

WEBHOOK_EXAMPLES = load_webhook_examples()

def format_facebook_webhook(webhook_data):
    """
    Formats webhook data into Facebook Marketing API format
    
    Facebook sends webhooks in the following format:
    {
      "object": "ad_account",
      "entry": [
        {
          "id": "ad_account_id",
          "time": timestamp,
          "changes": [
            {
              "field": "field_name",
              "value": {...}
            }
          ]
        }
      ]
    }
    """
    field_name = webhook_data.get('field', 'unknown')
    value = webhook_data.get('value', {})
    
    # Extract ad_account_id from value if present
    ad_account_id = value.get('ad_account_id', '123456789')
    
    return {
        "object": "ad_account",
        "entry": [
            {
                "id": str(ad_account_id),
                "time": int(time.time()),
                "changes": [
                    {
                        "field": field_name,
                        "value": value
                    }
                ]
            }
        ]
    }

def format_facebook_webhook_array(webhook_type, num_entries=2, num_changes_per_entry=None):
    """
    Formats webhook array into Facebook Marketing API format
    
    Facebook can send multiple entries and multiple changes in each entry.
    
    Args:
        webhook_type: Webhook type (e.g., 'creative_fatigue')
        num_entries: Number of entries in the array
        num_changes_per_entry: List of number of changes for each entry (if None, uses 2 for each)
    
    Returns:
        Dictionary with formatted webhook array data
    """
    
    if webhook_type not in WEBHOOK_EXAMPLES:
        raise ValueError(f"Unknown webhook type: {webhook_type}")
    
    base_data = WEBHOOK_EXAMPLES[webhook_type]
    field_name = base_data.get('field', 'unknown')
    
    # Generate number of changes for each entry
    if num_changes_per_entry is None:
        num_changes_per_entry = [2] * num_entries
    
    entries = []
    base_time = int(time.time())
    
    for entry_idx in range(num_entries):
        ad_account_id = f"{111111111111 + entry_idx}"
        changes = []
        
        num_changes = num_changes_per_entry[entry_idx] if entry_idx < len(num_changes_per_entry) else 2
        
        for change_idx in range(num_changes):
            # Create unique data for each change
            if webhook_type == 'creative_fatigue':
                fatigue_levels = ['HIGH', 'MEDIUM', 'LOW']
                fatigue_level = random.choice(fatigue_levels)
                
                value = {
                    "ad_account_id": ad_account_id,
                    "adgroup_id": str(313213 + change_idx),
                    "creative_fatigue_level": fatigue_level,
                    "creative_fatigue_message": f"Your ad fatigue changed to {fatigue_level.lower()}. To address the fatigued ad, please try to create a new ad with different images/videos under same campaign, expand your audience, or try Advantage+ Creative."
                }
            else:
                # For other types, use base data with unique IDs
                value = base_data.get('value', {}).copy()
                if 'ad_account_id' in value:
                    value['ad_account_id'] = ad_account_id
                if 'id' in value:
                    value['id'] = f"{value.get('id', '111111111111')}{change_idx}"
            
            changes.append({
                "field": field_name,
                "value": value
            })
        
        entries.append({
            "id": ad_account_id,
            "time": base_time + entry_idx,  # Different timestamps for each entry
            "changes": changes
        })
    
    return {
        "object": "ad_account",
        "entry": entries
    }

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Facebook Webhook Sender</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }
        .container {
            max-width: 900px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            padding: 30px;
        }
        h1 {
            color: #333;
            margin-bottom: 10px;
            font-size: 28px;
        }
        .subtitle {
            color: #666;
            margin-bottom: 30px;
            font-size: 14px;
        }
        .config {
            background: #f5f5f5;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 25px;
        }
        .config-item {
            margin-bottom: 8px;
            font-size: 14px;
        }
        .config-label {
            font-weight: 600;
            color: #555;
        }
        .webhook-list {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
            gap: 15px;
            margin-bottom: 25px;
        }
        .webhook-card {
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            padding: 15px;
            cursor: pointer;
            transition: all 0.3s ease;
            background: #fff;
        }
        .webhook-card:hover {
            border-color: #667eea;
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.2);
        }
        .webhook-card.selected {
            border-color: #667eea;
            background: #f0f4ff;
        }
        .webhook-name {
            font-weight: 600;
            color: #333;
            margin-bottom: 5px;
            text-transform: capitalize;
        }
        .webhook-field {
            font-size: 12px;
            color: #666;
            font-family: monospace;
        }
        .preview {
            background: #1e1e1e;
            color: #d4d4d4;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 20px;
            max-height: 300px;
            overflow-y: auto;
            font-family: 'Courier New', monospace;
            font-size: 13px;
        }
        .button-group {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
        }
        button {
            padding: 12px 24px;
            border: none;
            border-radius: 6px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s ease;
        }
        .btn-send {
            background: #667eea;
            color: white;
            flex: 1;
        }
        .btn-send:hover {
            background: #5568d3;
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
        }
        .btn-verify {
            background: #10b981;
            color: white;
        }
        .btn-verify:hover {
            background: #059669;
        }
        .result {
            margin-top: 20px;
            padding: 15px;
            border-radius: 8px;
            display: none;
        }
        .result.success {
            background: #d1fae5;
            color: #065f46;
            border: 1px solid #10b981;
        }
        .result.error {
            background: #fee2e2;
            color: #991b1b;
            border: 1px solid #ef4444;
        }
        .result-title {
            font-weight: 600;
            margin-bottom: 8px;
        }
        .result-content {
            font-family: monospace;
            font-size: 12px;
            white-space: pre-wrap;
            word-break: break-all;
        }
        .mode-selector {
            background: #f5f5f5;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 20px;
        }
        .mode-option {
            display: flex;
            align-items: center;
            margin-bottom: 10px;
        }
        .mode-option input[type="radio"] {
            margin-right: 8px;
        }
        .mode-option label {
            font-weight: 600;
            cursor: pointer;
            margin-right: 15px;
        }
        .array-config {
            margin-top: 15px;
            padding-top: 15px;
            border-top: 1px solid #ddd;
            display: none;
        }
        .array-config.active {
            display: block;
        }
        .array-input-group {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            margin-bottom: 10px;
        }
        .array-input {
            display: flex;
            flex-direction: column;
        }
        .array-input label {
            font-size: 12px;
            color: #666;
            margin-bottom: 5px;
        }
        .array-input input {
            padding: 8px;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-size: 14px;
        }
        .info-text {
            font-size: 12px;
            color: #666;
            font-style: italic;
            margin-top: 5px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📡 Facebook Webhook Sender</h1>
        <p class="subtitle">Send test webhooks for Facebook Marketing API</p>
        
        <div class="config">
            <div class="config-item">
                <span class="config-label">Webhook URL:</span> {{ webhook_url }}
            </div>
            <div class="config-item">
                <span class="config-label">Verify Token:</span> {{ verify_token }}
            </div>
        </div>

        <div class="webhook-list">
            {% for name, data in webhooks.items() %}
            <div class="webhook-card" onclick="selectWebhook('{{ name }}')" id="card-{{ name }}">
                <div class="webhook-name">{{ name.replace('_', ' ') }}</div>
                <div class="webhook-field">field: {{ data.field }}</div>
            </div>
            {% endfor %}
        </div>

        <div class="mode-selector">
            <div class="mode-option">
                <input type="radio" id="mode-single" name="sendMode" value="single" checked onchange="updatePreview()">
                <label for="mode-single">Single Webhook</label>
                <span style="font-size: 12px; color: #666;">(one entry, one change)</span>
            </div>
            <div class="mode-option">
                <input type="radio" id="mode-array" name="sendMode" value="array" onchange="updatePreview()">
                <label for="mode-array">Webhook Array</label>
                <span style="font-size: 12px; color: #666;">(multiple entries and changes)</span>
            </div>
            <div class="array-config" id="arrayConfig">
                <div class="array-input-group">
                    <div class="array-input">
                        <label>Number of entries:</label>
                        <input type="number" id="numEntries" value="2" min="1" max="5" onchange="updatePreview()">
                        <span class="info-text">Number of ad accounts</span>
                    </div>
                    <div class="array-input">
                        <label>Changes per entry:</label>
                        <input type="number" id="numChanges" value="2" min="1" max="5" onchange="updatePreview()">
                        <span class="info-text">Number of changes per account</span>
                    </div>
                </div>
            </div>
        </div>

        <div class="preview" id="preview">
            Select a webhook to preview
        </div>

        <div class="button-group">
            <button class="btn-send" onclick="sendWebhook()">Send Webhook</button>
            <button class="btn-verify" onclick="verifyWebhook()">Verify (GET)</button>
        </div>

        <div class="result" id="result"></div>
    </div>

    <script>
        const webhooks = {{ webhooks_json|safe }};
        let selectedWebhook = null;
        
        // Function to format webhook into Facebook format
        function formatFacebookWebhook(webhookData) {
            const fieldName = webhookData.field || 'unknown';
            const value = webhookData.value || {};
            const adAccountId = value.ad_account_id || '123456789';
            
            return {
                "object": "ad_account",
                "entry": [
                    {
                        "id": String(adAccountId),
                        "changes": [
                            {
                                "field": fieldName,
                                "value": value
                            }
                        ]
                    }
                ]
            };
        }

        function selectWebhook(name) {
            selectedWebhook = name;
            
            // Update visual selection
            document.querySelectorAll('.webhook-card').forEach(card => {
                card.classList.remove('selected');
            });
            document.getElementById('card-' + name).classList.add('selected');
            
            // Update preview
            updatePreview();
        }
        
        function updatePreview() {
            if (!selectedWebhook) {
                document.getElementById('preview').textContent = 'Select a webhook to preview';
                return;
            }
            
            const mode = document.querySelector('input[name="sendMode"]:checked').value;
            const arrayConfig = document.getElementById('arrayConfig');
            
            if (mode === 'array') {
                arrayConfig.classList.add('active');
                // Show simplified preview for array (will be loaded from server on send)
                const numEntries = parseInt(document.getElementById('numEntries').value) || 2;
                const numChanges = parseInt(document.getElementById('numChanges').value) || 2;
                document.getElementById('preview').textContent = 
                    `Will send an array with ${numEntries} entries, ${numChanges} changes each.\n\nSend a test request to view the full structure.`;
            } else {
                arrayConfig.classList.remove('active');
                const formattedData = formatFacebookWebhook(webhooks[selectedWebhook]);
                document.getElementById('preview').textContent = 
                    JSON.stringify(formattedData, null, 2);
            }
        }

        async function sendWebhook() {
            if (!selectedWebhook) {
                alert('Please select a webhook');
                return;
            }

            const resultDiv = document.getElementById('result');
            resultDiv.style.display = 'block';
            resultDiv.className = 'result';
            resultDiv.innerHTML = '<div class="result-title">Sending...</div>';

            try {
                const mode = document.querySelector('input[name="sendMode"]:checked').value;
                let requestBody = {
                    webhook_type: selectedWebhook
                };
                
                if (mode === 'array') {
                    const numEntries = parseInt(document.getElementById('numEntries').value) || 2;
                    const numChanges = parseInt(document.getElementById('numChanges').value) || 2;
                    requestBody.array_mode = true;
                    requestBody.num_entries = numEntries;
                    requestBody.num_changes_per_entry = numChanges;
                }

                const response = await fetch('/send', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(requestBody)
                });

                const data = await response.json();
                
                if (data.success) {
                    resultDiv.className = 'result success';
                    let responseText = `Status: ${data.status_code}\nResponse: ${data.response}`;
                    if (data.preview) {
                        responseText += `\n\nSent data:\n${JSON.stringify(data.preview, null, 2)}`;
                    }
                    resultDiv.innerHTML = `
                        <div class="result-title">✅ Successfully sent!</div>
                        <div class="result-content">${responseText}</div>
                    `;
                    // If it was an array, show it in preview
                    if (data.preview && mode === 'array') {
                        document.getElementById('preview').textContent = 
                            JSON.stringify(data.preview, null, 2);
                    }
                } else {
                    resultDiv.className = 'result error';
                    resultDiv.innerHTML = `
                        <div class="result-title">❌ Error</div>
                        <div class="result-content">${data.error}</div>
                    `;
                }
            } catch (error) {
                resultDiv.className = 'result error';
                resultDiv.innerHTML = `
                    <div class="result-title">❌ Error</div>
                    <div class="result-content">${error.message}</div>
                `;
            }
        }

        async function verifyWebhook() {
            const resultDiv = document.getElementById('result');
            resultDiv.style.display = 'block';
            resultDiv.className = 'result';
            resultDiv.innerHTML = '<div class="result-title">Verifying...</div>';

            try {
                const response = await fetch('/verify', {
                    method: 'GET'
                });

                const data = await response.json();
                
                if (data.success) {
                    resultDiv.className = 'result success';
                    resultDiv.innerHTML = `
                        <div class="result-title">✅ Verification successful!</div>
                        <div class="result-content">Challenge: ${data.challenge}</div>
                    `;
                } else {
                    resultDiv.className = 'result error';
                    resultDiv.innerHTML = `
                        <div class="result-title">❌ Verification error</div>
                        <div class="result-content">${data.error}</div>
                    `;
                }
            } catch (error) {
                resultDiv.className = 'result error';
                resultDiv.innerHTML = `
                    <div class="result-title">❌ Error</div>
                    <div class="result-content">${error.message}</div>
                `;
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """Main page with interface"""
    try:
        return render_template_string(
            HTML_TEMPLATE,
            webhooks=WEBHOOK_EXAMPLES,
            webhooks_json=json.dumps(WEBHOOK_EXAMPLES),
            webhook_url=WEBHOOK_URL,
            verify_token=VERIFY_TOKEN
        )
    except Exception as e:
        return f"Error loading page: {str(e)}", 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Page not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

@app.route('/send', methods=['POST'])
def send_webhook():
    """Send webhook to specified URL"""
    try:
        data = request.get_json()
        webhook_type = data.get('webhook_type')
        
        if webhook_type not in WEBHOOK_EXAMPLES:
            return jsonify({
                'success': False,
                'error': f'Unknown webhook type: {webhook_type}'
            }), 400
        
        # Check if array is needed
        if data.get('array_mode'):
            num_entries = data.get('num_entries', 2)
            num_changes_per_entry = data.get('num_changes_per_entry', 2)
            
            # If num_changes_per_entry is a single number, create a list of identical values
            if isinstance(num_changes_per_entry, int):
                num_changes_list = [num_changes_per_entry] * num_entries
            else:
                num_changes_list = num_changes_per_entry
            
            formatted_data = format_facebook_webhook_array(
                webhook_type, 
                num_entries=num_entries,
                num_changes_per_entry=num_changes_list
            )
        else:
            webhook_data = WEBHOOK_EXAMPLES[webhook_type]
            # Format data into Facebook Webhook format
            formatted_data = format_facebook_webhook(webhook_data)
        
        # Send POST request
        response = requests.post(
            WEBHOOK_URL,
            json=formatted_data,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        
        result = {
            'success': True,
            'status_code': response.status_code,
            'response': response.text[:500]  # Limit response length
        }
        
        # If it was an array, add preview for display
        if data.get('array_mode'):
            result['preview'] = formatted_data
        
        return jsonify(result)
    
    except requests.exceptions.RequestException as e:
        return jsonify({
            'success': False,
            'error': f'Error sending request: {str(e)}'
        }), 500
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Unexpected error: {str(e)}'
        }), 500

@app.route('/verify', methods=['GET'])
def verify_webhook():
    """Webhook verification simulation (Facebook GET request)"""
    try:
        # Facebook sends GET request with verification parameters
        # In reality, this should be handled by your webhook endpoint
        # Here we just show what should be sent
        
        challenge = "test_challenge_12345"
        
        verify_url = f"{WEBHOOK_URL}?hub.mode=subscribe&hub.verify_token={VERIFY_TOKEN}&hub.challenge={challenge}"
        
        response = requests.get(verify_url, timeout=10)
        
        return jsonify({
            'success': True,
            'challenge': challenge,
            'verify_url': verify_url,
            'response': response.text[:200]
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Verification error: {str(e)}'
        }), 500

@app.route('/api/send/<webhook_type>', methods=['POST'])
def api_send_webhook(webhook_type):
    """API endpoint for programmatic webhook sending"""
    try:
        if webhook_type not in WEBHOOK_EXAMPLES:
            return jsonify({
                'success': False,
                'error': f'Unknown webhook type: {webhook_type}'
            }), 404
        
        webhook_data = WEBHOOK_EXAMPLES[webhook_type]
        
        # Allow overriding data via JSON body
        custom_data = request.get_json(silent=True)
        if custom_data:
            # If data is already in Facebook format, use as is
            if 'object' in custom_data and 'entry' in custom_data:
                formatted_data = custom_data
            else:
                # Otherwise format it
                webhook_data = custom_data
                formatted_data = format_facebook_webhook(webhook_data)
        else:
            # Format data into Facebook Webhook format
            formatted_data = format_facebook_webhook(webhook_data)
        
        response = requests.post(
            WEBHOOK_URL,
            json=formatted_data,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        
        return jsonify({
            'success': True,
            'webhook_type': webhook_type,
            'status_code': response.status_code,
            'response': response.text
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    print("=" * 60)
    print("Facebook Webhook Sender")
    print("=" * 60)
    print(f"Webhook URL: {WEBHOOK_URL}")
    print(f"Verify Token: {VERIFY_TOKEN}")
    print(f"Loaded webhooks: {len(WEBHOOK_EXAMPLES)}")
    print("=" * 60)
    print("\nAvailable webhooks:")
    for name in WEBHOOK_EXAMPLES.keys():
        print(f"  - {name}")
    print("\n" + "=" * 60)
    print("Open in browser: http://127.0.0.1:5000 or http://localhost:5000")
    print("=" * 60 + "\n")
    
    # Run on localhost to avoid permission issues
    app.run(debug=True, host='127.0.0.1', port=5000, threaded=True)

