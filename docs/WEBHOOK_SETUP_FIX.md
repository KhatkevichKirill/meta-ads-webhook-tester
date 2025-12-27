# Fixing POST Request Issues in n8n Webhook

## Problem
Error: `"This webhook is not registered for POST requests. Did you mean to make a GET request?"`

## Solution

### Option 1: Configuration via n8n Interface (Recommended)

1. Open your "Meta Ads Dispatcher" workflow in n8n
2. Click on the **Webhook** node
3. In node settings, find the **"HTTP Method"** or **"Methods"** parameter
4. Make sure the following is selected:
   - ✅ **POST** (for receiving data from Facebook)
   - ✅ **GET** (for verification from Facebook)
   
   Or select **"Any"** / **"All Methods"** if such option is available

5. Save changes
6. Activate the workflow (if not already activated)

### Option 2: Creating Two Separate Webhook Nodes

If n8n doesn't allow selecting multiple methods simultaneously:

1. **Create first Webhook node for GET (verification):**
   - Path: `fb-marketing-webhook-verify`
   - HTTP Method: `GET`
   - Connect to "Check Mode" → "Verify Token" → "Respond Challenge" node

2. **Create second Webhook node for POST (data):**
   - Path: `fb-marketing-webhook`
   - HTTP Method: `POST`
   - Connect to "Check Mode" → "Route by Field" node

3. Update URL in our service `webhook_sender.py` if needed

### Option 3: Using Single Webhook with Method Check

Change the logic in the "Check Mode" node to check the HTTP request method:

1. In the "Check Mode" node, add a condition checking `$json.method` or `$json.request?.method`
2. If `GET` → verification
3. If `POST` → data processing

## Verification After Configuration

1. Make sure the workflow is activated (toggle in the top right corner)
2. Check the webhook URL in n8n:
   - Production: `https://your-n8n-instance.com/webhook/fb-marketing-webhook`
   - Test: `https://your-n8n-instance.com/webhook-test/fb-marketing-webhook`
3. Make sure the URL in `webhook_sender.py` matches the URL in n8n

## Important Notes

- **Production vs Test mode**: In n8n, webhook can work in two modes:
  - Production: `/webhook/path` - requires activated workflow
  - Test: `/webhook-test/path` - works for testing even if workflow is not activated

- **Path in URL**: Make sure the path `fb-marketing-webhook` in webhook node settings matches the path in the URL:
  - If the webhook node has path `fb-marketing-webhook`
  - Then the full URL will be: `https://your-n8n-instance.com/webhook-test/fb-marketing-webhook`

## Testing

After configuration, test:

1. **GET request (verification):**
   ```bash
   curl "https://your-n8n-instance.com/webhook-test/fb-marketing-webhook?hub.mode=subscribe&hub.verify_token=your_verify_token&hub.challenge=test123"
   ```
   Should return `test123`

2. **POST request (data):**
   ```bash
   python3 send_webhook.py creative_fatigue
   ```
   Should return a successful response and the workflow should execute in n8n
