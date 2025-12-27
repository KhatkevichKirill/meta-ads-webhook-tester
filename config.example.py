"""
Example configuration file
Copy this file to config.py and fill in your values
Or use environment variables
"""

# Your n8n webhook endpoint URL
# Examples:
# - For testing: http://localhost:5678/webhook-test/your-webhook-path
# - For production: https://your-n8n-instance.com/webhook/your-webhook-path
WEBHOOK_URL = 'http://localhost:5678/webhook-test/your-webhook-path'

# Verify token for webhook verification (must match settings in Facebook/n8n)
VERIFY_TOKEN = 'your_verify_token_here'
