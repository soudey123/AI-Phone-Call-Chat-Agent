# Twilio Setup Guide

This guide helps you configure Twilio for phone call handling.

## Step 1: Create Twilio Account

1. Go to [twilio.com](https://www.twilio.com)
2. Sign up for a free account
3. Verify your email and phone number

## Step 2: Get a Phone Number

1. Go to **Phone Numbers** → **Buy a Number**
2. Choose a number with **Voice** capability
3. Note down the number (e.g., +1234567890)

## Step 3: Get Credentials

1. Go to **Account** → **API Keys & Tokens**
2. Copy your **Account SID**
3. Copy your **Auth Token**

## Step 4: Configure Your Application

Add to your `.env` file:

```env
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+1234567890
```

## Step 5: Configure Webhook URLs

### For Incoming Calls

1. Go to **Phone Numbers** → **Manage** → **Active Numbers**
2. Click on your number
3. Under **Voice & Fax**, set:
   - **A Call Comes In**: Webhook
   - **URL**: `https://your-domain.com/api/voice/incoming`
   - **HTTP Method**: POST

### For Call Status Updates (Optional)

Set **Status Callback URL** to:
`https://your-domain.com/api/voice/status`

## Step 6: Test Your Setup

1. Start your application
2. Call your Twilio number
3. You should hear the AI greeting

## Exposing Local Development

For testing locally, use ngrok:

```bash
# Install ngrok
npm install -g ngrok

# Start your app
python -m src.main

# In another terminal, expose port 8000
ngrok http 8000
```

Use the ngrok URL (e.g., `https://abc123.ngrok.io`) as your webhook base URL.

## Voice Configuration Options

### Change Voice

In `src/telephony/twilio_handler.py`, modify the `voice` parameter:

```python
gather.say(message, voice='Polly.Joanna')  # Female US English
gather.say(message, voice='Polly.Matthew')  # Male US English
gather.say(message, voice='Polly.Amy')      # Female UK English
```

Available voices: [Twilio Voice List](https://www.twilio.com/docs/voice/twiml/say#voice)

### Adjust Speech Recognition

```python
gather = Gather(
    input='speech',
    speech_timeout='auto',      # Auto-detect when user stops
    language='en-US',           # US English
    speech_model='phone_call',  # Optimized for phone calls
    enhanced=True,              # Enhanced speech recognition
)
```

## Handling Multiple Languages

To support multiple languages:

1. Detect language from caller input
2. Adjust the `language` parameter
3. Use appropriate voice for responses

```python
# Example for Spanish
gather.say(mensaje, voice='Polly.Miguel', language='es-MX')
```

## Cost Considerations

### Twilio Pricing (approximate)
- Phone number: $1/month
- Incoming calls: $0.0085/minute
- Outgoing calls: $0.014/minute
- SMS: $0.0075/message

### Cost Optimization
- Use `speech_timeout='auto'` to minimize silence charges
- Implement call duration limits
- Use SMS for confirmations instead of voice

## Troubleshooting

### Calls Not Connecting

1. Verify webhook URL is publicly accessible
2. Check Twilio error logs in Console → Monitor → Logs
3. Ensure your app is running and responding

### Poor Speech Recognition

1. Enable enhanced speech recognition
2. Use `phone_call` speech model
3. Ask callers to speak clearly

### TwiML Errors

1. Validate TwiML at [Twilio TwiML Validator](https://www.twilio.com/docs/voice/twiml)
2. Check for XML syntax errors
3. Ensure all URLs are absolute

## Security Best Practices

1. **Validate Twilio Requests**
   ```python
   from twilio.request_validator import RequestValidator
   validator = RequestValidator(auth_token)
   ```

2. **Use HTTPS** for all webhook URLs

3. **Don't expose Auth Token** in client-side code

4. **Monitor for fraud** in Twilio Console

## Sample TwiML Response

```xml
<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Gather input="speech" action="/api/voice/process" method="POST">
        <Say voice="Polly.Joanna">
            Thank you for calling. How can I help you today?
        </Say>
    </Gather>
    <Say>I didn't catch that. Please try again.</Say>
    <Redirect>/api/voice/incoming</Redirect>
</Response>
```

## Support Resources

- [Twilio Voice Docs](https://www.twilio.com/docs/voice)
- [TwiML Reference](https://www.twilio.com/docs/voice/twiml)
- [Twilio Console](https://console.twilio.com)
