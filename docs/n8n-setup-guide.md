# n8n Workflow Setup Guide

This guide walks you through setting up the AI Agent workflow in n8n.

## Prerequisites

- n8n instance (self-hosted or cloud)
- SMTP credentials for email
- Twilio account for SMS
- (Optional) Slack workspace
- (Optional) PostgreSQL database

## Step 1: Import the Workflow

1. Log in to your n8n instance
2. Click **Workflows** in the sidebar
3. Click **Import from File**
4. Select `n8n/ai-call-chat-agent-workflow.json`
5. Click **Import**

## Step 2: Configure Credentials

### SMTP (Email)

1. Go to **Credentials** → **New**
2. Search for "SMTP"
3. Configure:
   - **Host**: Your SMTP server (e.g., `smtp.gmail.com`)
   - **Port**: 587 (TLS) or 465 (SSL)
   - **User**: Your email address
   - **Password**: App password or SMTP password
4. Save as "SMTP Credentials"

### Twilio (SMS)

1. Go to **Credentials** → **New**
2. Search for "Twilio"
3. Configure:
   - **Account SID**: From Twilio Console
   - **Auth Token**: From Twilio Console
4. Save as "Twilio Credentials"

### Slack (Optional)

1. Go to **Credentials** → **New**
2. Search for "Slack"
3. Configure with OAuth or Bot Token
4. Save as "Slack Credentials"

### PostgreSQL (Optional)

1. Go to **Credentials** → **New**
2. Search for "Postgres"
3. Configure your database connection
4. Save as "Database Credentials"

## Step 3: Configure Environment Variables

In n8n, set these environment variables:

```env
NOTIFICATION_EMAIL=manager@yourbusiness.com
MANAGER_EMAIL=manager@yourbusiness.com
SMS_NOTIFICATION_NUMBER=+1234567890
POS_WEBHOOK_URL=https://your-pos-system.com/api/orders
```

## Step 4: Activate the Workflow

1. Open the imported workflow
2. Click the **Active** toggle in the top-right
3. Copy the webhook URL shown

## Step 5: Connect Your AI Agent

Update your `.env` file:

```env
N8N_WEBHOOK_URL=https://your-n8n.com/webhook/ai-agent-webhook
```

## Workflow Overview

```
Webhook Trigger
    │
    ├─→ Is Reservation? ─→ Send Email
    │
    ├─→ Is Takeout Order? ─→ Send Email ─→ Send to POS
    │
    ├─→ Save to Database ─→ Action Required? ─→ Slack Alert
    │
    └─→ Send SMS ─→ Response

Hourly Trigger ─→ Get Stats ─→ Slack Report
```

## Customization

### Adding New Notification Channels

1. Add a new node (Discord, Teams, etc.)
2. Connect it to the webhook trigger
3. Configure the message template

### Modifying Email Templates

Edit the HTML in the "Send Email" nodes to match your branding.

### Adding CRM Integration

1. Add an HTTP Request node
2. Configure your CRM's API endpoint
3. Map the conversation data to CRM fields

## Troubleshooting

### Webhook Not Receiving Data

1. Check the webhook URL is correct
2. Verify the workflow is active
3. Check n8n logs for errors

### Emails Not Sending

1. Verify SMTP credentials
2. Check if your email provider requires app passwords
3. Test with a simpler email first

### SMS Not Sending

1. Verify Twilio credentials
2. Check phone number format (+1234567890)
3. Verify Twilio account has credits

## Sample Webhook Payload

```json
{
  "event": "conversation_summary",
  "conversation_id": "abc-123",
  "conversation_type": "chat",
  "customer_name": "John Doe",
  "customer_phone": "+1234567890",
  "detected_intent": "reservation",
  "summary": "Customer wants to book a table for 4 on Friday at 7pm",
  "action_required": false,
  "timestamp": "2024-01-15T18:30:00Z",
  "reservation": {
    "confirmation_code": "RES-ABC123",
    "party_size": 4,
    "date": "2024-01-19",
    "time": "19:00"
  }
}
```

## Support

For issues with the workflow:
1. Check the n8n execution logs
2. Review the workflow error handling
3. Open an issue in the repository
