"""
API routes for AI Phone Call & Chat Agent
"""
from fastapi import APIRouter, Request, HTTPException, Form
from fastapi.responses import HTMLResponse, Response
from typing import Optional

from src.models import (
    ChatRequest,
    ChatResponse,
    ConversationType,
    ReservationRequest,
)
from src.agent.ai_agent import AIAgent
from src.telephony.twilio_handler import TwilioHandler
from src.notifications.notifier import NotificationService
from src.data.menu import get_menu_by_category, format_menu_for_ai


# Initialize services
agent = AIAgent()
twilio_handler = TwilioHandler()
notification_service = NotificationService()

# Create routers
chat_router = APIRouter(prefix="/api/chat", tags=["Chat"])
voice_router = APIRouter(prefix="/api/voice", tags=["Voice"])
webhook_router = APIRouter(prefix="/api/webhook", tags=["Webhooks"])
menu_router = APIRouter(prefix="/api/menu", tags=["Menu"])


# ============================================
# Chat Endpoints
# ============================================

@chat_router.post("/start")
async def start_chat(
    customer_phone: Optional[str] = None,
    customer_name: Optional[str] = None,
):
    """Start a new chat conversation"""
    conversation_id = agent.create_conversation(
        ConversationType.CHAT,
        customer_phone=customer_phone,
        customer_name=customer_name,
    )

    return {
        "conversation_id": conversation_id,
        "message": "Chat started. How can I help you today?"
    }


@chat_router.post("/message", response_model=ChatResponse)
async def send_message(request: ChatRequest):
    """Send a message and get AI response"""
    # Create conversation if not exists
    if not request.conversation_id:
        conversation_id = agent.create_conversation(
            ConversationType.CHAT,
            customer_phone=request.customer_phone,
            customer_name=request.customer_name,
        )
    else:
        conversation_id = request.conversation_id
        if not agent.get_conversation(conversation_id):
            raise HTTPException(status_code=404, detail="Conversation not found")

    # Process message
    response = await agent.process_message(conversation_id, request.message)

    # Get conversation for intent
    conversation = agent.get_conversation(conversation_id)

    return ChatResponse(
        response=response,
        conversation_id=conversation_id,
        detected_intent=conversation.detected_intent if conversation else None,
    )


@chat_router.post("/end/{conversation_id}")
async def end_chat(conversation_id: str, send_notifications: bool = True):
    """End a chat conversation and optionally send notifications"""
    conversation = agent.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # Generate summary
    summary = await agent.end_conversation(conversation_id)

    # Send notifications
    notifications = []
    if send_notifications:
        notifications = await notification_service.send_all_notifications(summary)

    return {
        "summary": summary.dict(),
        "notifications_sent": len([n for n in notifications if n.success])
    }


# ============================================
# Voice (Phone) Endpoints
# ============================================

@voice_router.post("/incoming")
async def handle_incoming_call(request: Request):
    """Handle incoming Twilio voice call"""
    form_data = await request.form()

    call_sid = form_data.get("CallSid", "")
    from_number = form_data.get("From", "")

    # Create conversation
    conversation_id = agent.create_conversation(
        ConversationType.PHONE_CALL,
        customer_phone=from_number,
    )

    # Generate greeting TwiML
    twiml = twilio_handler.create_greeting_response(conversation_id)

    return Response(content=twiml, media_type="application/xml")


@voice_router.post("/process")
async def process_voice_input(
    request: Request,
    conversation_id: str,
):
    """Process speech input from caller"""
    form_data = await request.form()
    speech_result = form_data.get("SpeechResult", "")

    if not speech_result:
        twiml = twilio_handler.create_error_twiml()
        return Response(content=twiml, media_type="application/xml")

    conversation = agent.get_conversation(conversation_id)
    if not conversation:
        twiml = twilio_handler.create_error_twiml()
        return Response(content=twiml, media_type="application/xml")

    # Process with AI
    response = await agent.process_message(conversation_id, speech_result)

    # Check for end phrases
    end_phrases = ["goodbye", "bye", "that's all", "thank you", "thanks", "no thanks"]
    should_end = any(phrase in speech_result.lower() for phrase in end_phrases)

    # Generate TwiML response
    twiml = twilio_handler.create_response_twiml(
        response,
        conversation_id,
        continue_conversation=not should_end
    )

    return Response(content=twiml, media_type="application/xml")


@voice_router.post("/status")
async def handle_call_status(request: Request):
    """Handle call status callback from Twilio"""
    form_data = await request.form()

    call_sid = form_data.get("CallSid", "")
    call_status = form_data.get("CallStatus", "")

    # If call ended, send notifications
    if call_status in ["completed", "busy", "no-answer", "failed"]:
        # Find conversation by call SID (in production, store this mapping)
        # For now, just log
        print(f"Call {call_sid} ended with status: {call_status}")

    return {"status": "received"}


@voice_router.post("/welcome")
async def welcome_redirect(conversation_id: str):
    """Redirect handler for repeat welcome"""
    twiml = twilio_handler.create_greeting_response(conversation_id)
    return Response(content=twiml, media_type="application/xml")


# ============================================
# Webhook Endpoints (for n8n and integrations)
# ============================================

@webhook_router.post("/reservation")
async def create_reservation_webhook(request: ReservationRequest):
    """Webhook to create a reservation (can be called from n8n)"""
    # Create a mock conversation for the reservation
    conversation_id = agent.create_conversation(
        ConversationType.CHAT,
        customer_phone=request.phone,
        customer_name=request.customer_name,
    )

    reservation = agent.create_reservation(
        conversation_id=conversation_id,
        customer_name=request.customer_name,
        phone=request.phone,
        party_size=request.party_size,
        date=request.date,
        time=request.time,
        special_requests=request.special_requests,
    )

    return {
        "success": True,
        "reservation": reservation.dict(),
    }


@webhook_router.post("/order")
async def create_order_webhook(
    customer_name: str,
    phone: str,
    items: list[dict],
    pickup_time: Optional[str] = None,
    special_instructions: Optional[str] = None,
):
    """Webhook to create an order (can be called from n8n)"""
    conversation_id = agent.create_conversation(
        ConversationType.CHAT,
        customer_phone=phone,
        customer_name=customer_name,
    )

    order = agent.create_order(
        conversation_id=conversation_id,
        customer_name=customer_name,
        phone=phone,
        items=items,
        pickup_time=pickup_time,
        special_instructions=special_instructions,
    )

    return {
        "success": True,
        "order": order.dict(),
    }


@webhook_router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "AI Phone Call & Chat Agent",
        "ai_provider": agent.provider,
    }


# ============================================
# Menu Endpoints
# ============================================

@menu_router.get("/")
async def get_menu():
    """Get full menu"""
    categories = get_menu_by_category()
    return {
        "categories": [cat.dict() for cat in categories]
    }


@menu_router.get("/text")
async def get_menu_text():
    """Get menu as formatted text"""
    return {
        "menu": format_menu_for_ai()
    }
