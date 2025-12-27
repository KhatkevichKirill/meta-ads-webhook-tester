#!/usr/bin/env python3
"""
CLI utility for quick webhook sending
Usage: python send_webhook.py <webhook_type>
"""

import json
import os
import sys
import requests
from pathlib import Path

WEBHOOK_URL = os.getenv('WEBHOOK_URL', 'http://localhost:5678/webhook-test/your-webhook-path')
VERIFY_TOKEN = os.getenv('VERIFY_TOKEN', 'your_verify_token_here')
WEBHOOK_DIR = Path(__file__).parent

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

def format_facebook_webhook(webhook_data):
    """
    Formats webhook data into Facebook Marketing API format
    
    Facebook sends webhooks in the following format:
    {
      "object": "ad_account",
      "entry": [
        {
          "id": "ad_account_id",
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
                "changes": [
                    {
                        "field": field_name,
                        "value": value
                    }
                ]
            }
        ]
    }

def list_webhooks(webhooks):
    """Prints list of available webhooks"""
    print("\nAvailable webhooks:")
    print("-" * 50)
    for name in sorted(webhooks.keys()):
        field = webhooks[name].get('field', 'N/A')
        print(f"  {name:30} (field: {field})")
    print("-" * 50)

def send_webhook(webhook_type, webhooks):
    """Sends the selected webhook"""
    if webhook_type not in webhooks:
        print(f"❌ Error: webhook '{webhook_type}' not found")
        list_webhooks(webhooks)
        return False
    
    webhook_data = webhooks[webhook_type]
    
    # Format data into Facebook Webhook format
    formatted_data = format_facebook_webhook(webhook_data)
    
    print(f"\n📤 Sending webhook: {webhook_type}")
    print(f"📍 URL: {WEBHOOK_URL}")
    print(f"📋 Data (Facebook format): {json.dumps(formatted_data, indent=2, ensure_ascii=False)}")
    print("\nSending...")
    
    try:
        response = requests.post(
            WEBHOOK_URL,
            json=formatted_data,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        
        print(f"\n✅ Success!")
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {response.text[:200]}")
        
        return True
    
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Error sending: {e}")
        return False

def main():
    webhooks = load_webhook_examples()
    
    if len(sys.argv) < 2:
        print("Facebook Webhook Sender (CLI)")
        print("=" * 50)
        list_webhooks(webhooks)
        print("\nUsage:")
        print(f"  python {sys.argv[0]} <webhook_type>")
        print("\nExample:")
        print(f"  python {sys.argv[0]} creative_fatigue")
        sys.exit(1)
    
    webhook_type = sys.argv[1]
    
    if webhook_type in ['-h', '--help', 'help']:
        list_webhooks(webhooks)
        sys.exit(0)
    
    success = send_webhook(webhook_type, webhooks)
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()


