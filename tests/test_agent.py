"""
Tests for AI Agent
"""
import pytest
from src.agent.ai_agent import AIAgent
from src.models import ConversationType, IntentType


@pytest.fixture
def agent():
    """Create AI agent instance for testing"""
    return AIAgent()


def test_create_conversation(agent):
    """Test creating a new conversation"""
    conversation_id = agent.create_conversation(
        ConversationType.CHAT,
        customer_phone="+1234567890",
        customer_name="Test User"
    )
    assert conversation_id is not None
    assert len(conversation_id) > 0


def test_get_conversation(agent):
    """Test retrieving a conversation"""
    conversation_id = agent.create_conversation(ConversationType.CHAT)
    conversation = agent.get_conversation(conversation_id)
    assert conversation is not None
    assert conversation.id == conversation_id


def test_get_nonexistent_conversation(agent):
    """Test retrieving a non-existent conversation"""
    conversation = agent.get_conversation("nonexistent-id")
    assert conversation is None


@pytest.mark.asyncio
async def test_detect_intent_hours(agent):
    """Test intent detection for hours"""
    intent = await agent.detect_intent("What are your hours?")
    assert intent == IntentType.HOURS


@pytest.mark.asyncio
async def test_detect_intent_reservation(agent):
    """Test intent detection for reservation"""
    intent = await agent.detect_intent("I want to make a reservation")
    assert intent == IntentType.RESERVATION


@pytest.mark.asyncio
async def test_detect_intent_order(agent):
    """Test intent detection for takeout"""
    intent = await agent.detect_intent("I'd like to place a takeout order")
    assert intent == IntentType.TAKEOUT_ORDER


@pytest.mark.asyncio
async def test_detect_intent_menu(agent):
    """Test intent detection for menu questions"""
    intent = await agent.detect_intent("What vegetarian options do you have?")
    assert intent == IntentType.MENU_QUESTION


@pytest.mark.asyncio
async def test_process_message(agent):
    """Test processing a message"""
    conversation_id = agent.create_conversation(ConversationType.CHAT)
    response = await agent.process_message(conversation_id, "What are your hours?")
    assert response is not None
    assert len(response) > 0


def test_create_reservation(agent):
    """Test creating a reservation"""
    conversation_id = agent.create_conversation(ConversationType.CHAT)
    reservation = agent.create_reservation(
        conversation_id=conversation_id,
        customer_name="John Doe",
        phone="+1234567890",
        party_size=4,
        date="2024-12-25",
        time="19:00",
        special_requests="Window seat please"
    )
    assert reservation is not None
    assert reservation.party_size == 4
    assert reservation.confirmation_code is not None


def test_create_order(agent):
    """Test creating an order"""
    conversation_id = agent.create_conversation(ConversationType.CHAT)
    order = agent.create_order(
        conversation_id=conversation_id,
        customer_name="Jane Doe",
        phone="+1234567890",
        items=[
            {"name": "Margherita", "quantity": 2},
            {"name": "Tiramisu", "quantity": 1}
        ],
        pickup_time="18:30"
    )
    assert order is not None
    assert len(order.items) == 2
    assert order.total > 0
    assert order.confirmation_code is not None
