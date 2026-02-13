# AI Call + Chat Agent - Logical Workflow

## System Architecture Overview

This document provides a comprehensive overview of the AI Phone Call & Chat Agent workflow, designed for AI engineers to understand the system architecture, data flow, and integration points.

---

## Table of Contents

1. [High-Level Architecture](#high-level-architecture)
2. [Core Components](#core-components)
3. [Conversation Flow](#conversation-flow)
4. [Intent Detection & Processing](#intent-detection--processing)
5. [n8n Workflow Integration](#n8n-workflow-integration)
6. [Notification Pipeline](#notification-pipeline)
7. [Data Models](#data-models)
8. [API Endpoints](#api-endpoints)

---

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              CUSTOMER TOUCHPOINTS                            │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐                │
│    │  📞 Phone    │    │  💬 Web Chat │    │  📱 SMS      │                │
│    │  (Twilio)    │    │  (Widget)    │    │  (Twilio)    │                │
│    └──────┬───────┘    └──────┬───────┘    └──────┬───────┘                │
│           │                   │                   │                         │
└───────────┼───────────────────┼───────────────────┼─────────────────────────┘
            │                   │                   │
            └───────────────────┼───────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              AI AGENT CORE                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│    ┌────────────────────────────────────────────────────────────────┐       │
│    │                      FastAPI Application                        │       │
│    │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐│       │
│    │  │ /api/voice  │  │ /api/chat   │  │ /api/webhook            ││       │
│    │  │ Endpoints   │  │ Endpoints   │  │ Endpoints               ││       │
│    │  └──────┬──────┘  └──────┬──────┘  └───────────┬─────────────┘│       │
│    │         │                │                     │               │       │
│    │         └────────────────┼─────────────────────┘               │       │
│    │                          │                                     │       │
│    │                          ▼                                     │       │
│    │         ┌────────────────────────────────────┐                │       │
│    │         │          AI Agent Core              │                │       │
│    │         │  ┌──────────────────────────────┐  │                │       │
│    │         │  │     Intent Detection         │  │                │       │
│    │         │  │  (hours/reservation/order/   │  │                │       │
│    │         │  │   menu/general/complaint)    │  │                │       │
│    │         │  └──────────────────────────────┘  │                │       │
│    │         │  ┌──────────────────────────────┐  │                │       │
│    │         │  │   Conversation Management    │  │                │       │
│    │         │  │   (context, history, state)  │  │                │       │
│    │         │  └──────────────────────────────┘  │                │       │
│    │         │  ┌──────────────────────────────┐  │                │       │
│    │         │  │    Response Generation       │  │                │       │
│    │         │  │    (OpenAI / Claude)         │  │                │       │
│    │         │  └──────────────────────────────┘  │                │       │
│    │         └────────────────────────────────────┘                │       │
│    └────────────────────────────────────────────────────────────────┘       │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           NOTIFICATION LAYER                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│    ┌───────────────────────────────────────────────────────────────────┐    │
│    │                    Notification Service                            │    │
│    │                                                                    │    │
│    │   ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐             │    │
│    │   │  Email  │  │   SMS   │  │   n8n   │  │   POS   │             │    │
│    │   │  SMTP   │  │ Twilio  │  │ Webhook │  │ Webhook │             │    │
│    │   └────┬────┘  └────┬────┘  └────┬────┘  └────┬────┘             │    │
│    │        │            │            │            │                   │    │
│    └────────┼────────────┼────────────┼────────────┼───────────────────┘    │
│             │            │            │            │                        │
└─────────────┼────────────┼────────────┼────────────┼────────────────────────┘
              │            │            │            │
              ▼            ▼            ▼            ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           EXTERNAL SYSTEMS                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│    ┌──────────┐  ┌──────────┐  ┌──────────────────────┐  ┌──────────┐      │
│    │  📧      │  │  📱      │  │  🔄 n8n Workflow     │  │  🖥️      │      │
│    │  Email   │  │  Phone   │  │  ┌────────────────┐  │  │  POS     │      │
│    │  Inbox   │  │  (SMS)   │  │  │ Route by Intent│  │  │  System  │      │
│    │          │  │          │  │  │ Send Alerts    │  │  │          │      │
│    │          │  │          │  │  │ Log to DB      │  │  │          │      │
│    │          │  │          │  │  │ Slack/Reports  │  │  │          │      │
│    │          │  │          │  │  └────────────────┘  │  │          │      │
│    └──────────┘  └──────────┘  └──────────────────────┘  └──────────┘      │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Core Components

### 1. AI Agent (`src/agent/ai_agent.py`)

The central intelligence of the system.

```
┌─────────────────────────────────────────────────────────────────┐
│                        AIAgent Class                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────────┐    ┌─────────────────────────────────┐│
│  │    Attributes       │    │         Methods                  ││
│  ├─────────────────────┤    ├─────────────────────────────────┤│
│  │ • settings          │    │ • create_conversation()         ││
│  │ • conversations{}   │    │ • get_conversation()            ││
│  │ • reservations{}    │    │ • detect_intent()               ││
│  │ • orders{}          │    │ • process_message()             ││
│  │ • client (AI)       │    │ • end_conversation()            ││
│  │ • provider          │    │ • create_reservation()          ││
│  │ • model             │    │ • create_order()                ││
│  └─────────────────────┘    │ • _generate_response()          ││
│                              │ • _generate_summary()           ││
│                              └─────────────────────────────────┘│
│                                                                  │
│  AI Provider Support:                                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                      │
│  │  OpenAI  │  │ Anthropic│  │   Demo   │                      │
│  │  GPT-4   │  │  Claude  │  │  (local) │                      │
│  └──────────┘  └──────────┘  └──────────┘                      │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### 2. Intent Types

```
┌─────────────────────────────────────────────────────────────────┐
│                      Intent Classification                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Customer Message ──► Intent Detection ──► Action               │
│                                                                  │
│  ┌─────────────────┬────────────────────┬────────────────────┐ │
│  │     Intent      │   Example Phrases   │      Action        │ │
│  ├─────────────────┼────────────────────┼────────────────────┤ │
│  │ HOURS           │ "What time do you   │ Return business    │ │
│  │                 │  close?"            │ hours              │ │
│  ├─────────────────┼────────────────────┼────────────────────┤ │
│  │ RESERVATION     │ "Book a table for   │ Collect details,   │ │
│  │                 │  4 tomorrow"        │ create reservation │ │
│  ├─────────────────┼────────────────────┼────────────────────┤ │
│  │ TAKEOUT_ORDER   │ "I want to order    │ Process order,     │ │
│  │                 │  pizza for pickup"  │ send to POS        │ │
│  ├─────────────────┼────────────────────┼────────────────────┤ │
│  │ MENU_QUESTION   │ "Do you have        │ Search menu,       │ │
│  │                 │  vegan options?"    │ return items       │ │
│  ├─────────────────┼────────────────────┼────────────────────┤ │
│  │ COMPLAINT       │ "My order was       │ Apologize, flag    │ │
│  │                 │  wrong"             │ for manager        │ │
│  ├─────────────────┼────────────────────┼────────────────────┤ │
│  │ GENERAL_INQUIRY │ "Where are you      │ Provide info       │ │
│  │                 │  located?"          │                    │ │
│  └─────────────────┴────────────────────┴────────────────────┘ │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Conversation Flow

### Phone Call Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           PHONE CALL FLOW                                    │
└─────────────────────────────────────────────────────────────────────────────┘

    Customer                    Twilio                     AI Agent
       │                          │                           │
       │  ──── Dials Number ────► │                           │
       │                          │                           │
       │                          │ ── POST /api/voice ─────► │
       │                          │    /incoming              │
       │                          │                           │
       │                          │ ◄─── TwiML Response ───── │
       │                          │      (Greeting +          │
       │                          │       Gather Speech)      │
       │                          │                           │
       │  ◄─── AI Greeting ────── │                           │
       │  "Thank you for          │                           │
       │   calling..."            │                           │
       │                          │                           │
       │  ──── Speaks Request ──► │                           │
       │  "I want to make         │                           │
       │   a reservation"         │                           │
       │                          │ ── POST /api/voice ─────► │
       │                          │    /process               │
       │                          │    {SpeechResult}         │
       │                          │                           │
       │                          │         ┌─────────────────┤
       │                          │         │ Intent Detection│
       │                          │         │ → RESERVATION   │
       │                          │         │                 │
       │                          │         │ Generate        │
       │                          │         │ Response        │
       │                          │         └─────────────────┤
       │                          │                           │
       │                          │ ◄─── TwiML Response ───── │
       │                          │      (AI Response +       │
       │                          │       Continue Gather)    │
       │                          │                           │
       │  ◄─── AI Response ────── │                           │
       │  "How many people        │                           │
       │   in your party?"        │                           │
       │                          │                           │
       │         ...conversation continues...                 │
       │                          │                           │
       │  ──── "Goodbye" ───────► │                           │
       │                          │                           │
       │                          │ ── POST /process ───────► │
       │                          │                           │
       │                          │         ┌─────────────────┤
       │                          │         │ End Conversation│
       │                          │         │ Generate Summary│
       │                          │         │ Send Notifs     │
       │                          │         └─────────────────┤
       │                          │                           │
       │  ◄─── Hangup ─────────── │                           │
       │                          │                           │
       ▼                          ▼                           ▼
```

### Chat Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                             CHAT FLOW                                        │
└─────────────────────────────────────────────────────────────────────────────┘

    Customer (Browser)              FastAPI                    AI Agent
           │                           │                           │
           │  ── POST /api/chat ─────► │                           │
           │     /start                │                           │
           │                           │ ── create_conversation ─► │
           │                           │                           │
           │  ◄─ {conversation_id} ─── │ ◄─── conversation_id ──── │
           │                           │                           │
           │  ── POST /api/chat ─────► │                           │
           │     /message              │                           │
           │     {message,             │                           │
           │      conversation_id}     │                           │
           │                           │ ── process_message ─────► │
           │                           │                           │
           │                           │    ┌─────────────────────┤
           │                           │    │ 1. Add to history   │
           │                           │    │ 2. Detect intent    │
           │                           │    │ 3. Query AI (GPT/   │
           │                           │    │    Claude)          │
           │                           │    │ 4. Store response   │
           │                           │    └─────────────────────┤
           │                           │                           │
           │  ◄─ {response,       ──── │ ◄─── response ─────────── │
           │      detected_intent}     │                           │
           │                           │                           │
           │      ...continues...      │                           │
           │                           │                           │
           │  ── POST /api/chat ─────► │                           │
           │     /end/{id}             │                           │
           │                           │ ── end_conversation ────► │
           │                           │                           │
           │                           │    ┌─────────────────────┤
           │                           │    │ 1. Generate summary │
           │                           │    │ 2. Send to n8n      │
           │                           │    │ 3. Email/SMS/POS    │
           │                           │    └─────────────────────┤
           │                           │                           │
           │  ◄─ {summary} ─────────── │                           │
           │                           │                           │
           ▼                           ▼                           ▼
```

---

## Intent Detection & Processing

### Intent Detection Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        INTENT DETECTION PIPELINE                             │
└─────────────────────────────────────────────────────────────────────────────┘

                              User Message
                                   │
                                   ▼
                    ┌──────────────────────────────┐
                    │      Preprocessing           │
                    │  • Lowercase                 │
                    │  • Clean text                │
                    └──────────────┬───────────────┘
                                   │
                    ┌──────────────┴───────────────┐
                    │                              │
               Demo Mode?                     AI Mode?
                    │                              │
                    ▼                              ▼
        ┌───────────────────────┐    ┌───────────────────────┐
        │   Keyword Matching    │    │    LLM Classification │
        │                       │    │                       │
        │ "hour/open/close"     │    │  Prompt:              │
        │    → HOURS            │    │  "Based on message,   │
        │                       │    │   identify intent:    │
        │ "reserv/book/table"   │    │   HOURS, RESERVATION, │
        │    → RESERVATION      │    │   TAKEOUT_ORDER..."   │
        │                       │    │                       │
        │ "order/takeout/pickup"│    │  Model: GPT-4/Claude  │
        │    → TAKEOUT_ORDER    │    │                       │
        │                       │    │  Temperature: 0       │
        │ "menu/food/vegetarian"│    │  (deterministic)      │
        │    → MENU_QUESTION    │    │                       │
        └───────────┬───────────┘    └───────────┬───────────┘
                    │                              │
                    └──────────────┬───────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────┐
                    │       Intent Result          │
                    │  (IntentType enum)           │
                    └──────────────┬───────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────┐
                    │   Store in Conversation      │
                    │   conversation.detected_     │
                    │   intent = result            │
                    └──────────────────────────────┘
```

### Response Generation Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       RESPONSE GENERATION PIPELINE                           │
└─────────────────────────────────────────────────────────────────────────────┘

                         Conversation Object
                                │
                                ▼
              ┌─────────────────────────────────────┐
              │         Build System Prompt         │
              │                                     │
              │  Template Variables:                │
              │  • {business_name}                  │
              │  • {business_hours}                 │
              │  • {menu}                           │
              │  • {conversation_type_instructions} │
              │                                     │
              │  Phone Call → Short responses       │
              │  Chat → Detailed responses          │
              │  SMS → Brief, character-limited     │
              └─────────────────┬───────────────────┘
                                │
                                ▼
              ┌─────────────────────────────────────┐
              │      Prepare Message History        │
              │                                     │
              │  messages = [                       │
              │    {role: "system", content: ...},  │
              │    {role: "user", content: ...},    │
              │    {role: "assistant", content:...},│
              │    {role: "user", content: ...}     │
              │  ]                                  │
              └─────────────────┬───────────────────┘
                                │
              ┌─────────────────┴─────────────────┐
              │                                   │
         OpenAI API                        Anthropic API
              │                                   │
              ▼                                   ▼
    ┌──────────────────┐              ┌──────────────────┐
    │ client.chat.     │              │ client.messages. │
    │ completions.     │              │ create(          │
    │ create(          │              │   model=claude,  │
    │   model=gpt-4,   │              │   system=...,    │
    │   messages=...,  │              │   messages=...   │
    │   max_tokens=500 │              │ )                │
    │ )                │              │                  │
    └────────┬─────────┘              └────────┬─────────┘
             │                                  │
             └────────────────┬─────────────────┘
                              │
                              ▼
              ┌─────────────────────────────────────┐
              │        Extract Response Text        │
              │                                     │
              │  OpenAI: response.choices[0].       │
              │          message.content            │
              │                                     │
              │  Claude: response.content[0].text   │
              └─────────────────┬───────────────────┘
                                │
                                ▼
              ┌─────────────────────────────────────┐
              │   Add to Conversation History       │
              │   Return to User                    │
              └─────────────────────────────────────┘
```

---

## n8n Workflow Integration

### Webhook Data Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         n8n WEBHOOK DATA FLOW                                │
└─────────────────────────────────────────────────────────────────────────────┘

    AI Agent                                              n8n Workflow
        │                                                      │
        │  ── POST /webhook/ai-agent-webhook ───────────────► │
        │                                                      │
        │  Payload:                                           │
        │  {                                                  │
        │    "event": "conversation_summary",                 │
        │    "conversation_id": "uuid",                       │
        │    "conversation_type": "chat|phone_call|sms",      │
        │    "customer_name": "John Doe",                     │
        │    "customer_phone": "+1234567890",                 │
        │    "detected_intent": "reservation",                │
        │    "summary": "Customer booked table for 4...",     │
        │    "action_required": false,                        │
        │    "timestamp": "2024-01-15T18:30:00Z",            │
        │                                                     │
        │    // If reservation:                               │
        │    "reservation": {                                 │
        │      "confirmation_code": "RES-ABC123",             │
        │      "party_size": 4,                               │
        │      "date": "2024-01-19",                          │
        │      "time": "19:00",                               │
        │      "special_requests": "window seat"              │
        │    },                                               │
        │                                                     │
        │    // If order:                                     │
        │    "order": {                                       │
        │      "confirmation_code": "ORD-XYZ789",             │
        │      "items": [...],                                │
        │      "total": 45.99,                                │
        │      "pickup_time": "18:30"                         │
        │    }                                                │
        │  }                                                  │
        │                                                      │
        │  ◄── {"status": "processed"} ────────────────────── │
        │                                                      │
        ▼                                                      ▼
```

### n8n Workflow Logic

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         n8n WORKFLOW LOGIC                                   │
└─────────────────────────────────────────────────────────────────────────────┘

                              ┌─────────────────┐
                              │ Webhook Trigger │
                              │ /ai-agent-      │
                              │  webhook        │
                              └────────┬────────┘
                                       │
           ┌───────────────────────────┼───────────────────────────┐
           │                           │                           │
           ▼                           ▼                           ▼
┌─────────────────────┐    ┌─────────────────────┐    ┌─────────────────────┐
│   Intent Router     │    │   Save to Database  │    │   Send SMS Alert    │
│                     │    │                     │    │                     │
│ IF detected_intent  │    │ INSERT INTO         │    │ To: Manager Phone   │
│    == "reservation" │    │ conversations (     │    │ Message: AI Agent   │
│                     │    │   id, type, name,   │    │   handled {intent}  │
│ IF detected_intent  │    │   phone, intent,    │    │   from {customer}   │
│    == "takeout_     │    │   summary, ...      │    │                     │
│        order"       │    │ )                   │    │                     │
└──────────┬──────────┘    └──────────┬──────────┘    └──────────┬──────────┘
           │                           │                           │
           │                           │                           │
     ┌─────┴─────┐                     │                           │
     │           │                     │                           │
     ▼           ▼                     ▼                           │
┌─────────┐ ┌─────────┐     ┌─────────────────────┐               │
│ Reserv- │ │  Order  │     │  Check Action Req   │               │
│ ation   │ │  Flow   │     │                     │               │
│  Flow   │ │         │     │  IF action_required │               │
└────┬────┘ └────┬────┘     │     == true         │               │
     │           │          └──────────┬──────────┘               │
     │           │                     │                           │
     ▼           │                     ▼                           │
┌─────────────┐  │          ┌─────────────────────┐               │
│ Send Email  │  │          │   Slack Alert       │               │
│             │  │          │                     │               │
│ Subject:    │  │          │ Channel:            │               │
│ New Reserv- │  │          │ #restaurant-alerts  │               │
│ ation       │  │          │                     │               │
│             │  │          │ Message:            │               │
│ HTML Body:  │  │          │ 🚨 Action Required  │               │
│ • Customer  │  │          │ {summary}           │               │
│ • Party     │  │          │ {action_desc}       │               │
│ • Date/Time │  │          │                     │               │
└─────────────┘  │          └─────────────────────┘               │
                 │                                                 │
                 ▼                                                 │
     ┌───────────────────────┐                                    │
     │ Send Order Email      │                                    │
     │                       │                                    │
     │ + Send to POS System  │                                    │
     │   POST /api/orders    │                                    │
     │   {order_details}     │                                    │
     └───────────┬───────────┘                                    │
                 │                                                 │
                 └─────────────────────┬───────────────────────────┘
                                       │
                                       ▼
                              ┌─────────────────┐
                              │  Set Response   │
                              │  {status: ok}   │
                              └────────┬────────┘
                                       │
                                       ▼
                              ┌─────────────────┐
                              │ Respond to      │
                              │ Webhook         │
                              └─────────────────┘


┌─────────────────────────────────────────────────────────────────────────────┐
│                       HOURLY REPORT WORKFLOW                                 │
└─────────────────────────────────────────────────────────────────────────────┘

  ┌─────────────────┐      ┌─────────────────┐      ┌─────────────────┐
  │ Schedule        │      │ Query Database  │      │ Send Slack      │
  │ Trigger         │ ───► │                 │ ───► │ Report          │
  │ (Every Hour)    │      │ SELECT COUNT(*) │      │                 │
  │                 │      │ GROUP BY intent │      │ 📊 Hourly Stats │
  └─────────────────┘      └─────────────────┘      │ • Total: 25     │
                                                    │ • Reserv: 8     │
                                                    │ • Orders: 12    │
                                                    │ • Pending: 2    │
                                                    └─────────────────┘
```

---

## Notification Pipeline

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        NOTIFICATION PIPELINE                                 │
└─────────────────────────────────────────────────────────────────────────────┘

              ConversationSummary Object
                         │
                         ▼
         ┌───────────────────────────────────┐
         │     NotificationService.          │
         │     send_all_notifications()      │
         └───────────────┬───────────────────┘
                         │
    ┌────────────────────┼────────────────────┐
    │                    │                    │
    ▼                    ▼                    ▼
┌─────────┐        ┌─────────┐         ┌─────────┐
│  Email  │        │   SMS   │         │   n8n   │
│ Notif   │        │  Notif  │         │ Webhook │
└────┬────┘        └────┬────┘         └────┬────┘
     │                  │                   │
     │ SMTP             │ Twilio            │ HTTP POST
     │                  │ API               │
     ▼                  ▼                   ▼
┌─────────────┐  ┌─────────────┐    ┌─────────────────┐
│             │  │             │    │                 │
│  📧 Email   │  │  📱 SMS     │    │  🔄 n8n        │
│  Inbox      │  │  to Phone   │    │  Workflow      │
│             │  │             │    │                 │
│ Subject:    │  │ Message:    │    │ Triggers:      │
│ AI Agent:   │  │ 🤖 AI Agent │    │ • Email        │
│ Reservation │  │ RESERVATION │    │ • Slack        │
│             │  │ from John   │    │ • POS          │
│ Body:       │  │ [ACTION     │    │ • Database     │
│ HTML Report │  │  NEEDED]    │    │                │
│             │  │             │    │                │
└─────────────┘  └─────────────┘    └─────────────────┘
                                           │
                            ┌──────────────┴──────────────┐
                            │                             │
                            ▼                             ▼
                    ┌─────────────┐              ┌─────────────┐
                    │  🍕 POS     │              │  💬 Slack   │
                    │  System     │              │  Channel    │
                    │             │              │             │
                    │ Order:      │              │ Alert:      │
                    │ • Items     │              │ Manager     │
                    │ • Total     │              │ attention   │
                    │ • Pickup    │              │ needed!     │
                    └─────────────┘              └─────────────┘
```

---

## Data Models

### Entity Relationship

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          DATA MODEL RELATIONSHIPS                            │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────┐
│    Conversation     │
├─────────────────────┤
│ id: str (PK)        │
│ type: ConvType      │───────┐
│ customer: Customer  │       │
│ messages: [Message] │       │
│ detected_intent:    │       │
│   IntentType        │       │
│ started_at: datetime│       │
│ ended_at: datetime  │       │
│ summary: str        │       │
└──────────┬──────────┘       │
           │                  │
           │ 1:N              │
           ▼                  │
┌─────────────────────┐       │
│      Message        │       │
├─────────────────────┤       │
│ role: str           │       │
│ content: str        │       │
│ timestamp: datetime │       │
└─────────────────────┘       │
                              │
┌─────────────────────┐       │
│   CustomerInfo      │◄──────┘
├─────────────────────┤
│ id: str (PK)        │───────┬─────────────────────────┐
│ name: str           │       │                         │
│ phone: str          │       │                         │
│ email: str          │       │ 1:N                     │ 1:N
│ preferences: str    │       │                         │
└─────────────────────┘       │                         │
                              ▼                         ▼
                 ┌─────────────────────┐   ┌─────────────────────┐
                 │    Reservation      │   │    TakeoutOrder     │
                 ├─────────────────────┤   ├─────────────────────┤
                 │ id: str (PK)        │   │ id: str (PK)        │
                 │ party_size: int     │   │ items: [OrderItem]  │
                 │ date: str           │   │ subtotal: float     │
                 │ time: str           │   │ tax: float          │
                 │ status: ResStatus   │   │ total: float        │
                 │ special_requests    │   │ status: OrderStatus │
                 │ confirmation_code   │   │ pickup_time: str    │
                 └─────────────────────┘   │ confirmation_code   │
                                           └──────────┬──────────┘
                                                      │
                                                      │ 1:N
                                                      ▼
                                           ┌─────────────────────┐
                                           │     OrderItem       │
                                           ├─────────────────────┤
                                           │ menu_item_id: str   │
                                           │ name: str           │
                                           │ quantity: int       │
                                           │ price: float        │
                                           │ special_instructions│
                                           └─────────────────────┘
```

---

## API Endpoints

### Endpoint Map

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                            API ENDPOINTS                                     │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│ Chat API                                                                     │
├──────────────────────────────┬──────────────────────────────────────────────┤
│ POST /api/chat/start         │ Create new chat conversation                 │
│                              │ Returns: {conversation_id, message}          │
├──────────────────────────────┼──────────────────────────────────────────────┤
│ POST /api/chat/message       │ Send message, get AI response                │
│                              │ Body: {message, conversation_id?}            │
│                              │ Returns: {response, conversation_id, intent} │
├──────────────────────────────┼──────────────────────────────────────────────┤
│ POST /api/chat/end/{id}      │ End conversation, trigger notifications      │
│                              │ Returns: {summary, notifications_sent}       │
└──────────────────────────────┴──────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│ Voice API (Twilio Webhooks)                                                  │
├──────────────────────────────┬──────────────────────────────────────────────┤
│ POST /api/voice/incoming     │ Handle incoming call (Twilio webhook)        │
│                              │ Returns: TwiML (XML)                         │
├──────────────────────────────┼──────────────────────────────────────────────┤
│ POST /api/voice/process      │ Process speech input from Twilio             │
│                              │ Query: conversation_id                       │
│                              │ Body: {SpeechResult}                         │
│                              │ Returns: TwiML (XML)                         │
├──────────────────────────────┼──────────────────────────────────────────────┤
│ POST /api/voice/status       │ Call status callback                         │
│                              │ Body: {CallSid, CallStatus}                  │
└──────────────────────────────┴──────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│ Webhook API                                                                  │
├──────────────────────────────┬──────────────────────────────────────────────┤
│ GET  /api/webhook/health     │ Health check                                 │
│                              │ Returns: {status, service, ai_provider}      │
├──────────────────────────────┼──────────────────────────────────────────────┤
│ POST /api/webhook/reservation│ Create reservation via webhook               │
│                              │ Body: ReservationRequest                     │
│                              │ Returns: {success, reservation}              │
├──────────────────────────────┼──────────────────────────────────────────────┤
│ POST /api/webhook/order      │ Create order via webhook                     │
│                              │ Body: Order details                          │
│                              │ Returns: {success, order}                    │
└──────────────────────────────┴──────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│ Menu API                                                                     │
├──────────────────────────────┬──────────────────────────────────────────────┤
│ GET  /api/menu/              │ Get full menu by category                    │
│                              │ Returns: {categories: [...]}                 │
├──────────────────────────────┼──────────────────────────────────────────────┤
│ GET  /api/menu/text          │ Get menu as formatted text                   │
│                              │ Returns: {menu: "..."}                       │
└──────────────────────────────┴──────────────────────────────────────────────┘
```

---

## Sequence Diagram: Complete Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    COMPLETE RESERVATION FLOW SEQUENCE                        │
└─────────────────────────────────────────────────────────────────────────────┘

Customer   Twilio/Web   FastAPI   AIAgent   NotifSvc   n8n   Email   Slack
   │           │           │         │         │        │       │       │
   │──call────►│           │         │         │        │       │       │
   │           │──webhook─►│         │         │        │       │       │
   │           │           │─create──►│         │        │       │       │
   │           │           │◄─conv_id─│         │        │       │       │
   │           │◄──twiml───│         │         │        │       │       │
   │◄─greeting─│           │         │         │        │       │       │
   │           │           │         │         │        │       │       │
   │─"table    │           │         │         │        │       │       │
   │  for 4"──►│           │         │         │        │       │       │
   │           │─speech───►│         │         │        │       │       │
   │           │           │─process─►│         │        │       │       │
   │           │           │         │─intent──►│        │       │       │
   │           │           │         │◄─RESERV─│        │       │       │
   │           │           │         │─AI_call─►│        │       │       │
   │           │           │         │◄─response│        │       │       │
   │           │           │◄────────│         │        │       │       │
   │           │◄──twiml───│         │         │        │       │       │
   │◄─"what    │           │         │         │        │       │       │
   │  date?"───│           │         │         │        │       │       │
   │           │           │         │         │        │       │       │
   │...conversation continues...     │         │        │       │       │
   │           │           │         │         │        │       │       │
   │─"goodbye"►│           │         │         │        │       │       │
   │           │─webhook──►│         │         │        │       │       │
   │           │           │──end───►│         │        │       │       │
   │           │           │         │─summary─►│        │       │       │
   │           │           │         │         │─POST──►│       │       │
   │           │           │         │         │        │─send─►│       │
   │           │           │         │         │        │─alert────────►│
   │           │           │         │         │◄─ok────│       │       │
   │           │           │◄────────│         │        │       │       │
   │           │◄──twiml───│         │         │        │       │       │
   │◄─hangup───│           │         │         │        │       │       │
   │           │           │         │         │        │       │       │
   ▼           ▼           ▼         ▼         ▼        ▼       ▼       ▼

                        Manager receives:
                        • 📧 Email with reservation details
                        • 📱 SMS alert
                        • 💬 Slack notification
```

---

## Configuration Reference

### Environment Variables

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                      ENVIRONMENT CONFIGURATION                               │
└─────────────────────────────────────────────────────────────────────────────┘

┌────────────────────────┬─────────────────────────────────────────────────────┐
│ AI_PROVIDER            │ "openai" | "anthropic" | "demo"                     │
├────────────────────────┼─────────────────────────────────────────────────────┤
│ OPENAI_API_KEY         │ sk-... (OpenAI API key)                             │
├────────────────────────┼─────────────────────────────────────────────────────┤
│ ANTHROPIC_API_KEY      │ sk-ant-... (Anthropic API key)                      │
├────────────────────────┼─────────────────────────────────────────────────────┤
│ TWILIO_ACCOUNT_SID     │ AC... (Twilio Account SID)                          │
├────────────────────────┼─────────────────────────────────────────────────────┤
│ TWILIO_AUTH_TOKEN      │ Twilio Auth Token                                   │
├────────────────────────┼─────────────────────────────────────────────────────┤
│ TWILIO_PHONE_NUMBER    │ +1234567890 (Twilio phone number)                   │
├────────────────────────┼─────────────────────────────────────────────────────┤
│ N8N_WEBHOOK_URL        │ https://n8n.example.com/webhook/ai-agent            │
├────────────────────────┼─────────────────────────────────────────────────────┤
│ NOTIFICATION_EMAIL     │ manager@restaurant.com                              │
├────────────────────────┼─────────────────────────────────────────────────────┤
│ SMS_NOTIFICATION_NUMBER│ +1987654321 (Manager phone)                         │
├────────────────────────┼─────────────────────────────────────────────────────┤
│ POS_WEBHOOK_URL        │ https://pos.example.com/api/orders                  │
└────────────────────────┴─────────────────────────────────────────────────────┘
```

---

## Summary

This AI Call + Chat Agent implements a complete conversational AI system with:

1. **Multi-channel Input**: Phone calls (Twilio) and web chat
2. **Intelligent Processing**: Intent detection and context-aware responses
3. **Business Logic**: Reservation and order management
4. **Automated Notifications**: Email, SMS, webhooks, POS integration
5. **Workflow Automation**: n8n integration for customizable workflows

The architecture is designed to be:
- **Modular**: Each component can be replaced or extended
- **Scalable**: Stateless API design, easy to containerize
- **Configurable**: Environment-based configuration
- **Observable**: Logging and notification at each step
