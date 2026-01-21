# 🤖 AI Phone Call & Chat Agent

An AI-powered phone and chat agent for restaurants and businesses. Handles calls when staff is busy, manages reservations, takes takeout orders, answers menu questions, and sends summaries to phone, email, and POS systems.

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📞 **Phone Call Handling** | Answers calls using Twilio, provides natural voice conversations |
| 💬 **Chat Widget** | Embeddable chat widget for websites |
| 🕐 **Hours & Info** | Instantly provides business hours and location |
| 📅 **Reservations** | Takes and confirms table reservations |
| 🍕 **Takeout Orders** | Processes takeout orders with menu integration |
| 📧 **Smart Notifications** | Sends summaries to email, SMS, and POS |
| 🔄 **n8n Integration** | Ready-to-import workflow for automation |

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Twilio Account (for phone calls)
- OpenAI or Anthropic API key
- n8n instance (optional, for workflow automation)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/AI-Phone-Call-Chat-Agent.git
cd AI-Phone-Call-Chat-Agent
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Run the application**
```bash
python -m src.main
```

The API will be available at `http://localhost:8000`

- **API Docs**: http://localhost:8000/docs
- **Demo Page**: http://localhost:8000/demo

## 📋 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_API_KEY` | OpenAI API key | Yes* |
| `ANTHROPIC_API_KEY` | Anthropic API key | Yes* |
| `AI_PROVIDER` | `openai` or `anthropic` | Yes |
| `TWILIO_ACCOUNT_SID` | Twilio Account SID | For calls |
| `TWILIO_AUTH_TOKEN` | Twilio Auth Token | For calls |
| `TWILIO_PHONE_NUMBER` | Your Twilio phone number | For calls |
| `BUSINESS_NAME` | Your business name | Yes |
| `NOTIFICATION_EMAIL` | Email for notifications | Optional |
| `N8N_WEBHOOK_URL` | n8n webhook URL | Optional |

*At least one AI provider is required

See `.env.example` for all configuration options.

## 📡 API Endpoints

### Chat API

```bash
# Start a chat
POST /api/chat/start

# Send a message
POST /api/chat/message
{
  "message": "What are your hours?",
  "conversation_id": "optional-id"
}

# End chat and get summary
POST /api/chat/end/{conversation_id}
```

### Voice API (Twilio)

```bash
# Incoming call webhook
POST /api/voice/incoming

# Process speech input
POST /api/voice/process?conversation_id={id}
```

### Webhooks

```bash
# Create reservation
POST /api/webhook/reservation

# Create order
POST /api/webhook/order

# Health check
GET /api/webhook/health
```

## 🔄 n8n Workflow Setup

### Quick Import

1. Open your n8n instance
2. Go to **Workflows** → **Import from File**
3. Select `n8n/ai-call-chat-agent-workflow.json`
4. Configure credentials:
   - SMTP for emails
   - Twilio for SMS
   - (Optional) Slack for notifications
   - (Optional) Database for logging

### Workflow Features

The n8n workflow provides:
- 📧 Email notifications for all conversations
- 📱 SMS alerts for urgent matters
- 🍕 POS integration for orders
- 📊 Hourly reports
- 🔔 Slack alerts for action items

## 🏗️ Architecture

```
┌─────────────────┐     ┌─────────────────┐
│   Phone Call    │     │   Chat Widget   │
│   (Twilio)      │     │   (Web)         │
└────────┬────────┘     └────────┬────────┘
         │                       │
         └───────────┬───────────┘
                     │
              ┌──────▼──────┐
              │  AI Agent   │
              │  (FastAPI)  │
              └──────┬──────┘
                     │
         ┌───────────┼───────────┐
         │           │           │
    ┌────▼────┐ ┌────▼────┐ ┌────▼────┐
    │ OpenAI  │ │  n8n    │ │ Twilio  │
    │ Claude  │ │ Webhook │ │  SMS    │
    └─────────┘ └────┬────┘ └─────────┘
                     │
         ┌───────────┼───────────┐
         │           │           │
    ┌────▼────┐ ┌────▼────┐ ┌────▼────┐
    │  Email  │ │  Slack  │ │   POS   │
    └─────────┘ └─────────┘ └─────────┘
```

## 🎯 Use Cases

### Restaurant
- Answer after-hours calls
- Take reservation requests
- Process takeout orders
- Answer menu questions (dietary, allergens)
- Send order confirmations

### Retail Store
- Provide store hours
- Check product availability
- Handle general inquiries
- Route to appropriate staff

### Service Business
- Book appointments
- Answer FAQs
- Qualify leads
- Route urgent calls

## 📊 Investor POC Demo

Visit `/demo` for an interactive demonstration that showcases:

1. **Live Chat Interface** - Real-time AI conversation
2. **Key Metrics** - 24/7 availability, <3s response time
3. **Feature Overview** - All capabilities at a glance
4. **Workflow Visualization** - n8n integration flow

## 🔧 Development

### Project Structure

```
AI-Phone-Call-Chat-Agent/
├── src/
│   ├── agent/          # AI agent logic
│   ├── api/            # FastAPI routes
│   ├── data/           # Menu data
│   ├── notifications/  # Email, SMS, webhooks
│   ├── telephony/      # Twilio integration
│   ├── config.py       # Configuration
│   ├── models.py       # Data models
│   └── main.py         # Application entry
├── n8n/                # n8n workflow files
├── docs/               # Documentation
├── tests/              # Test files
├── .env.example        # Environment template
└── requirements.txt    # Dependencies
```

### Running Tests

```bash
pytest tests/
```

## 📄 License

MIT License

---

Built with ❤️ for businesses that want to provide 24/7 customer service without 24/7 staff.
