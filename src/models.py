"""
Data models for AI Phone Call & Chat Agent
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class ConversationType(str, Enum):
    """Type of conversation"""
    PHONE_CALL = "phone_call"
    CHAT = "chat"
    SMS = "sms"


class IntentType(str, Enum):
    """Types of customer intents"""
    HOURS = "hours"
    RESERVATION = "reservation"
    TAKEOUT_ORDER = "takeout_order"
    MENU_QUESTION = "menu_question"
    GENERAL_INQUIRY = "general_inquiry"
    COMPLAINT = "complaint"
    FEEDBACK = "feedback"
    UNKNOWN = "unknown"


class OrderStatus(str, Enum):
    """Status of takeout orders"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PREPARING = "preparing"
    READY = "ready"
    PICKED_UP = "picked_up"
    CANCELLED = "cancelled"


class ReservationStatus(str, Enum):
    """Status of reservations"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"
    NO_SHOW = "no_show"


# ============================================
# Menu Models
# ============================================

class MenuItem(BaseModel):
    """Menu item model"""
    id: str
    name: str
    description: str
    price: float
    category: str
    dietary_info: List[str] = []  # vegetarian, vegan, gluten-free, etc.
    allergens: List[str] = []
    available: bool = True
    popular: bool = False


class MenuCategory(BaseModel):
    """Menu category"""
    name: str
    items: List[MenuItem]


# ============================================
# Customer & Conversation Models
# ============================================

class CustomerInfo(BaseModel):
    """Customer information"""
    id: Optional[str] = None
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    preferences: Optional[str] = None
    notes: Optional[str] = None


class Message(BaseModel):
    """Chat/call message"""
    role: str  # "user", "assistant", "system"
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class Conversation(BaseModel):
    """Conversation session"""
    id: str
    type: ConversationType
    customer: CustomerInfo
    messages: List[Message] = []
    detected_intent: Optional[IntentType] = None
    started_at: datetime = Field(default_factory=datetime.utcnow)
    ended_at: Optional[datetime] = None
    summary: Optional[str] = None
    action_taken: Optional[str] = None


# ============================================
# Reservation Models
# ============================================

class ReservationRequest(BaseModel):
    """Reservation request from customer"""
    customer_name: str
    phone: str
    email: Optional[str] = None
    party_size: int
    date: str  # YYYY-MM-DD
    time: str  # HH:MM
    special_requests: Optional[str] = None


class Reservation(BaseModel):
    """Reservation record"""
    id: str
    customer: CustomerInfo
    party_size: int
    date: str
    time: str
    status: ReservationStatus = ReservationStatus.PENDING
    special_requests: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    confirmation_code: Optional[str] = None


# ============================================
# Order Models
# ============================================

class OrderItem(BaseModel):
    """Item in an order"""
    menu_item_id: str
    name: str
    quantity: int
    price: float
    special_instructions: Optional[str] = None


class TakeoutOrder(BaseModel):
    """Takeout order"""
    id: str
    customer: CustomerInfo
    items: List[OrderItem]
    subtotal: float
    tax: float
    total: float
    status: OrderStatus = OrderStatus.PENDING
    pickup_time: Optional[str] = None
    special_instructions: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    confirmation_code: Optional[str] = None


# ============================================
# Notification Models
# ============================================

class NotificationType(str, Enum):
    """Type of notification"""
    EMAIL = "email"
    SMS = "sms"
    POS = "pos"
    WEBHOOK = "webhook"


class Notification(BaseModel):
    """Notification to send"""
    type: NotificationType
    recipient: str
    subject: Optional[str] = None
    message: str
    data: Optional[dict] = None
    sent_at: Optional[datetime] = None
    success: bool = False


class ConversationSummary(BaseModel):
    """Summary of a conversation to send as notification"""
    conversation_id: str
    conversation_type: ConversationType
    customer_name: Optional[str]
    customer_phone: Optional[str]
    detected_intent: IntentType
    summary: str
    action_required: bool = False
    action_description: Optional[str] = None
    reservation: Optional[Reservation] = None
    order: Optional[TakeoutOrder] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# ============================================
# API Request/Response Models
# ============================================

class ChatRequest(BaseModel):
    """Incoming chat request"""
    message: str
    conversation_id: Optional[str] = None
    customer_phone: Optional[str] = None
    customer_name: Optional[str] = None


class ChatResponse(BaseModel):
    """Chat response"""
    response: str
    conversation_id: str
    detected_intent: Optional[IntentType] = None
    action_taken: Optional[str] = None


class CallWebhookData(BaseModel):
    """Twilio call webhook data"""
    CallSid: str
    From: str
    To: str
    CallStatus: str
    Direction: str


class VoiceResponse(BaseModel):
    """Response for voice calls"""
    twiml: str
    conversation_id: str
