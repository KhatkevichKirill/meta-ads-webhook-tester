# Testing Webhook Arrays

## Description

Facebook can send webhooks as arrays containing multiple `entry` (ad accounts), and each `entry` can contain multiple `changes` (modifications).

## Data Format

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
        },
        {
          "field": "creative_fatigue",
          "value": {
            "ad_account_id": "111111111111",
            "adgroup_id": "313214",
            "creative_fatigue_level": "MEDIUM",
            "creative_fatigue_message": "..."
          }
        }
      ]
    },
    {
      "id": "111111111112",
      "time": 1234567891,
      "changes": [
        {
          "field": "creative_fatigue",
          "value": {
            "ad_account_id": "111111111112",
            "adgroup_id": "313215",
            "creative_fatigue_level": "LOW",
            "creative_fatigue_message": "..."
          }
        }
      ]
    }
  ]
}
```

## Using the Web Interface

1. Open http://127.0.0.1:5000
2. Select webhook type (e.g., `creative_fatigue`)
3. Select **"Webhook Array"** mode
4. Configure parameters:
   - **Number of entries**: How many ad accounts will be in the array (1-5)
   - **Changes per entry**: How many changes will be in each account (1-5)
5. Click **"Send Webhook"**

## Expected Behavior in n8n

1. Webhook receives the data array
2. The **"Split Out Accounts"** node splits the `entry` array into separate records
3. The **"Split Out"** node splits the `changes` array inside each entry
4. Each entry + change combination is processed separately
5. Data is written to Google Sheets via the **"Append row in sheet"** node

## Verifying Results

After sending, check:
1. Workflow execution logs in n8n
2. Number of executed nodes should match the number of entries × changes
3. Google Sheets should contain records for each combination

## Testing Examples

### Test 1: 2 entries, 2 changes each
- Expected: 4 records in Google Sheets
- Verify that each entry is processed separately

### Test 2: 3 entries, 1 change each
- Expected: 3 records in Google Sheets
- Verify that each account's data is correct

### Test 3: 1 entry, 3 changes
- Expected: 3 records in Google Sheets
- All records should have the same ad_account_id
