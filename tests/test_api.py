"""
Tests for API endpoints
"""
import pytest
from fastapi.testclient import TestClient
from src.main import app


@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)


def test_root_endpoint(client):
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200


def test_demo_endpoint(client):
    """Test demo endpoint"""
    response = client.get("/demo")
    assert response.status_code == 200


def test_health_endpoint(client):
    """Test health check endpoint"""
    response = client.get("/api/webhook/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_start_chat(client):
    """Test starting a chat"""
    response = client.post("/api/chat/start")
    assert response.status_code == 200
    data = response.json()
    assert "conversation_id" in data


def test_send_message(client):
    """Test sending a message"""
    # First start a chat
    start_response = client.post("/api/chat/start")
    conversation_id = start_response.json()["conversation_id"]

    # Send a message
    response = client.post("/api/chat/message", json={
        "message": "What are your hours?",
        "conversation_id": conversation_id
    })
    assert response.status_code == 200
    data = response.json()
    assert "response" in data
    assert data["conversation_id"] == conversation_id


def test_get_menu(client):
    """Test getting the menu"""
    response = client.get("/api/menu/")
    assert response.status_code == 200
    data = response.json()
    assert "categories" in data
    assert len(data["categories"]) > 0


def test_get_menu_text(client):
    """Test getting menu as text"""
    response = client.get("/api/menu/text")
    assert response.status_code == 200
    data = response.json()
    assert "menu" in data
    assert len(data["menu"]) > 0


def test_voice_incoming_webhook(client):
    """Test voice incoming webhook"""
    response = client.post("/api/voice/incoming", data={
        "CallSid": "TEST123",
        "From": "+1234567890",
        "To": "+0987654321",
        "CallStatus": "ringing",
        "Direction": "inbound"
    })
    assert response.status_code == 200
    # Should return TwiML
    assert "Response" in response.text or "xml" in response.headers.get("content-type", "")


def test_reservation_webhook(client):
    """Test reservation webhook"""
    response = client.post("/api/webhook/reservation", json={
        "customer_name": "Test User",
        "phone": "+1234567890",
        "party_size": 4,
        "date": "2024-12-25",
        "time": "19:00"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "reservation" in data
