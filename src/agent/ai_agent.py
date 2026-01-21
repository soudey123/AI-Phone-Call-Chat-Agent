"""
Core AI Agent for handling phone calls and chat conversations
"""
import json
import uuid
from datetime import datetime
from typing import Optional

from src.config import get_settings
from src.models import (
    Conversation,
    ConversationType,
    Message,
    IntentType,
    CustomerInfo,
    Reservation,
    ReservationStatus,
    TakeoutOrder,
    OrderItem,
    OrderStatus,
    ConversationSummary,
)
from src.data.menu import format_menu_for_ai, get_menu_item_by_name, MENU_ITEMS
from src.agent.prompts import (
    SYSTEM_PROMPT_TEMPLATE,
    PHONE_CALL_INSTRUCTIONS,
    CHAT_INSTRUCTIONS,
    SMS_INSTRUCTIONS,
    INTENT_DETECTION_PROMPT,
    SUMMARY_PROMPT,
    RESERVATION_EXTRACTION_PROMPT,
    ORDER_EXTRACTION_PROMPT,
)


class AIAgent:
    """AI Agent for handling customer conversations"""

    def __init__(self):
        self.settings = get_settings()
        self.conversations: dict[str, Conversation] = {}
        self.reservations: dict[str, Reservation] = {}
        self.orders: dict[str, TakeoutOrder] = {}

        # Initialize AI client based on provider
        self._init_ai_client()

    def _init_ai_client(self):
        """Initialize the AI client (OpenAI or Anthropic)"""
        if self.settings.ai_provider == "openai" and self.settings.openai_api_key:
            from openai import OpenAI
            self.client = OpenAI(api_key=self.settings.openai_api_key)
            self.model = self.settings.openai_model
            self.provider = "openai"
        elif self.settings.ai_provider == "anthropic" and self.settings.anthropic_api_key:
            from anthropic import Anthropic
            self.client = Anthropic(api_key=self.settings.anthropic_api_key)
            self.model = self.settings.anthropic_model
            self.provider = "anthropic"
        else:
            # Demo mode - no actual AI, just scripted responses
            self.client = None
            self.provider = "demo"

    def _get_system_prompt(self, conversation_type: ConversationType) -> str:
        """Generate the system prompt for the AI"""
        # Get conversation type instructions
        if conversation_type == ConversationType.PHONE_CALL:
            type_instructions = PHONE_CALL_INSTRUCTIONS
        elif conversation_type == ConversationType.SMS:
            type_instructions = SMS_INSTRUCTIONS
        else:
            type_instructions = CHAT_INSTRUCTIONS

        # Format business hours
        hours = self.settings.get_business_hours()
        hours_text = "\n".join([f"- {day}: {time}" for day, time in hours.items()])

        return SYSTEM_PROMPT_TEMPLATE.format(
            business_name=self.settings.business_name,
            business_address=self.settings.business_address,
            business_phone=self.settings.business_phone,
            business_email=self.settings.business_email,
            business_hours=hours_text,
            menu=format_menu_for_ai(),
            conversation_type=conversation_type.value,
            conversation_type_instructions=type_instructions,
        )

    def create_conversation(
        self,
        conversation_type: ConversationType,
        customer_phone: Optional[str] = None,
        customer_name: Optional[str] = None,
    ) -> str:
        """Create a new conversation and return its ID"""
        conversation_id = str(uuid.uuid4())

        customer = CustomerInfo(
            id=str(uuid.uuid4()),
            phone=customer_phone,
            name=customer_name,
        )

        conversation = Conversation(
            id=conversation_id,
            type=conversation_type,
            customer=customer,
            messages=[],
        )

        # Add system message
        system_prompt = self._get_system_prompt(conversation_type)
        conversation.messages.append(
            Message(role="system", content=system_prompt)
        )

        self.conversations[conversation_id] = conversation
        return conversation_id

    def get_conversation(self, conversation_id: str) -> Optional[Conversation]:
        """Get a conversation by ID"""
        return self.conversations.get(conversation_id)

    async def detect_intent(self, message: str) -> IntentType:
        """Detect the customer's intent from their message"""
        prompt = INTENT_DETECTION_PROMPT.format(message=message)

        if self.provider == "demo":
            # Simple keyword-based intent detection for demo
            message_lower = message.lower()
            if any(word in message_lower for word in ["hour", "open", "close", "time"]):
                return IntentType.HOURS
            elif any(word in message_lower for word in ["reserv", "book", "table"]):
                return IntentType.RESERVATION
            elif any(word in message_lower for word in ["order", "takeout", "pickup", "to go"]):
                return IntentType.TAKEOUT_ORDER
            elif any(word in message_lower for word in ["menu", "food", "dish", "vegetarian", "vegan", "price", "ingredient"]):
                return IntentType.MENU_QUESTION
            else:
                return IntentType.GENERAL_INQUIRY

        try:
            if self.provider == "openai":
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=50,
                    temperature=0,
                )
                intent_str = response.choices[0].message.content.strip().upper()
            else:  # anthropic
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=50,
                    messages=[{"role": "user", "content": prompt}],
                )
                intent_str = response.content[0].text.strip().upper()

            # Map to IntentType
            intent_map = {
                "HOURS": IntentType.HOURS,
                "RESERVATION": IntentType.RESERVATION,
                "TAKEOUT_ORDER": IntentType.TAKEOUT_ORDER,
                "MENU_QUESTION": IntentType.MENU_QUESTION,
                "GENERAL_INQUIRY": IntentType.GENERAL_INQUIRY,
                "COMPLAINT": IntentType.COMPLAINT,
                "FEEDBACK": IntentType.FEEDBACK,
            }
            return intent_map.get(intent_str, IntentType.UNKNOWN)
        except Exception as e:
            print(f"Intent detection error: {e}")
            return IntentType.UNKNOWN

    async def process_message(
        self,
        conversation_id: str,
        user_message: str,
    ) -> str:
        """Process a user message and return AI response"""
        conversation = self.conversations.get(conversation_id)
        if not conversation:
            raise ValueError(f"Conversation {conversation_id} not found")

        # Add user message
        conversation.messages.append(
            Message(role="user", content=user_message)
        )

        # Detect intent if not already set
        if not conversation.detected_intent:
            conversation.detected_intent = await self.detect_intent(user_message)

        # Generate AI response
        response = await self._generate_response(conversation)

        # Add assistant response
        conversation.messages.append(
            Message(role="assistant", content=response)
        )

        return response

    async def _generate_response(self, conversation: Conversation) -> str:
        """Generate AI response based on conversation history"""
        if self.provider == "demo":
            return self._generate_demo_response(conversation)

        # Prepare messages for AI
        messages = []
        for msg in conversation.messages:
            if msg.role == "system":
                if self.provider == "anthropic":
                    continue  # Anthropic handles system differently
                messages.append({"role": "system", "content": msg.content})
            else:
                messages.append({"role": msg.role, "content": msg.content})

        try:
            if self.provider == "openai":
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=500,
                    temperature=0.7,
                )
                return response.choices[0].message.content
            else:  # anthropic
                system_msg = next(
                    (m.content for m in conversation.messages if m.role == "system"),
                    ""
                )
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=500,
                    system=system_msg,
                    messages=messages,
                )
                return response.content[0].text
        except Exception as e:
            print(f"AI response error: {e}")
            return "I apologize, but I'm having trouble processing your request. Please try again or call us directly."

    def _generate_demo_response(self, conversation: Conversation) -> str:
        """Generate demo responses without actual AI API"""
        intent = conversation.detected_intent
        last_message = conversation.messages[-1].content.lower() if conversation.messages else ""

        if intent == IntentType.HOURS:
            hours = self.settings.get_business_hours()
            hours_text = ", ".join([f"{day}: {time}" for day, time in hours.items()])
            return f"Our hours are: {hours_text}. Is there anything else I can help you with?"

        elif intent == IntentType.RESERVATION:
            if "party" in last_message or "people" in last_message:
                return "Great! And what date and time would you like to reserve for?"
            elif any(word in last_message for word in ["tomorrow", "today", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]):
                return "Perfect! Could I get a name and phone number for the reservation?"
            else:
                return "I'd be happy to help you make a reservation! How many people will be in your party?"

        elif intent == IntentType.TAKEOUT_ORDER:
            if "ready" in last_message or "pickup" in last_message:
                return "Your order will be ready in about 20-25 minutes. Can I get a name for the order?"
            else:
                return "I'd be happy to help you place a takeout order! What would you like to order? Our popular items include Spaghetti Carbonara, Margherita Pizza, and Chicken Parmigiana."

        elif intent == IntentType.MENU_QUESTION:
            if "vegetarian" in last_message:
                return "We have several vegetarian options including Fettuccine Alfredo ($17.99), Margherita Pizza ($16.99), Eggplant Parmigiana ($19.99), and Penne Arrabbiata ($15.99). Would you like more details on any of these?"
            elif "popular" in last_message or "recommend" in last_message:
                return "Our most popular dishes are Spaghetti Carbonara ($18.99), Lasagna Bolognese ($21.99), Margherita Pizza ($16.99), and our Tiramisu for dessert ($10.99). Would you like to hear more about any of these?"
            elif "gluten" in last_message:
                return "For gluten-free options, we have Caprese Salad ($12.99), Grilled Salmon ($28.99), Osso Buco ($38.99), Panna Cotta ($9.99), and Gelato ($7.99). We can also accommodate other dietary needs - just let us know!"
            else:
                return f"Our menu features authentic Italian cuisine including appetizers, pasta, pizza, main courses, and desserts. What type of dish are you interested in? I can give you more details on any item."

        elif intent == IntentType.COMPLAINT:
            return "I'm very sorry to hear that you had a less than perfect experience. Your feedback is important to us. Would you like me to have a manager contact you to discuss this further?"

        elif intent == IntentType.FEEDBACK:
            return "Thank you so much for your feedback! We really appreciate you taking the time to share your thoughts with us. Is there anything else I can help you with?"

        else:
            return f"Thank you for contacting {self.settings.business_name}! I can help you with our hours, making reservations, placing takeout orders, or answering questions about our menu. What can I help you with today?"

    async def end_conversation(self, conversation_id: str) -> ConversationSummary:
        """End a conversation and generate a summary"""
        conversation = self.conversations.get(conversation_id)
        if not conversation:
            raise ValueError(f"Conversation {conversation_id} not found")

        conversation.ended_at = datetime.utcnow()

        # Generate summary
        summary_text = await self._generate_summary(conversation)
        conversation.summary = summary_text

        # Determine if action is required
        action_required = conversation.detected_intent in [
            IntentType.RESERVATION,
            IntentType.TAKEOUT_ORDER,
            IntentType.COMPLAINT,
        ]

        return ConversationSummary(
            conversation_id=conversation_id,
            conversation_type=conversation.type,
            customer_name=conversation.customer.name,
            customer_phone=conversation.customer.phone,
            detected_intent=conversation.detected_intent or IntentType.UNKNOWN,
            summary=summary_text,
            action_required=action_required,
            action_description=self._get_action_description(conversation),
        )

    async def _generate_summary(self, conversation: Conversation) -> str:
        """Generate a summary of the conversation"""
        # Get conversation text
        conv_text = "\n".join([
            f"{msg.role.upper()}: {msg.content}"
            for msg in conversation.messages
            if msg.role != "system"
        ])

        if self.provider == "demo":
            # Simple demo summary
            intent = conversation.detected_intent or IntentType.UNKNOWN
            return f"Customer inquiry about {intent.value.replace('_', ' ')}. Conversation handled by AI agent."

        prompt = SUMMARY_PROMPT.format(conversation=conv_text)

        try:
            if self.provider == "openai":
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=300,
                    temperature=0.3,
                )
                return response.choices[0].message.content
            else:
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=300,
                    messages=[{"role": "user", "content": prompt}],
                )
                return response.content[0].text
        except Exception as e:
            print(f"Summary generation error: {e}")
            intent = conversation.detected_intent or IntentType.UNKNOWN
            return f"Customer inquiry about {intent.value.replace('_', ' ')}."

    def _get_action_description(self, conversation: Conversation) -> Optional[str]:
        """Get action description based on conversation intent"""
        intent = conversation.detected_intent
        if intent == IntentType.RESERVATION:
            return "Review and confirm reservation details"
        elif intent == IntentType.TAKEOUT_ORDER:
            return "Process and prepare takeout order"
        elif intent == IntentType.COMPLAINT:
            return "Manager follow-up required"
        return None

    def create_reservation(
        self,
        conversation_id: str,
        customer_name: str,
        phone: str,
        party_size: int,
        date: str,
        time: str,
        special_requests: Optional[str] = None,
    ) -> Reservation:
        """Create a reservation from conversation"""
        reservation_id = str(uuid.uuid4())
        confirmation_code = f"RES-{reservation_id[:8].upper()}"

        conversation = self.conversations.get(conversation_id)
        customer = conversation.customer if conversation else CustomerInfo(name=customer_name, phone=phone)
        customer.name = customer_name
        customer.phone = phone

        reservation = Reservation(
            id=reservation_id,
            customer=customer,
            party_size=party_size,
            date=date,
            time=time,
            special_requests=special_requests,
            status=ReservationStatus.CONFIRMED,
            confirmation_code=confirmation_code,
        )

        self.reservations[reservation_id] = reservation
        return reservation

    def create_order(
        self,
        conversation_id: str,
        customer_name: str,
        phone: str,
        items: list[dict],
        pickup_time: Optional[str] = None,
        special_instructions: Optional[str] = None,
    ) -> TakeoutOrder:
        """Create a takeout order from conversation"""
        order_id = str(uuid.uuid4())
        confirmation_code = f"ORD-{order_id[:8].upper()}"

        conversation = self.conversations.get(conversation_id)
        customer = conversation.customer if conversation else CustomerInfo(name=customer_name, phone=phone)
        customer.name = customer_name
        customer.phone = phone

        # Process order items
        order_items = []
        subtotal = 0.0
        for item_data in items:
            menu_item = get_menu_item_by_name(item_data.get("name", ""))
            if menu_item:
                quantity = item_data.get("quantity", 1)
                order_item = OrderItem(
                    menu_item_id=menu_item.id,
                    name=menu_item.name,
                    quantity=quantity,
                    price=menu_item.price,
                    special_instructions=item_data.get("special_instructions"),
                )
                order_items.append(order_item)
                subtotal += menu_item.price * quantity

        tax = subtotal * 0.0875  # 8.75% tax
        total = subtotal + tax

        order = TakeoutOrder(
            id=order_id,
            customer=customer,
            items=order_items,
            subtotal=round(subtotal, 2),
            tax=round(tax, 2),
            total=round(total, 2),
            pickup_time=pickup_time,
            special_instructions=special_instructions,
            status=OrderStatus.CONFIRMED,
            confirmation_code=confirmation_code,
        )

        self.orders[order_id] = order
        return order
