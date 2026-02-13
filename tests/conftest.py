"""
Pytest configuration and fixtures
"""
import pytest
import os
import sys

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Configure pytest-asyncio
pytest_plugins = ('pytest_asyncio',)


@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """Setup test environment variables"""
    os.environ.setdefault("AI_PROVIDER", "demo")
    os.environ.setdefault("BUSINESS_NAME", "Test Restaurant")
    os.environ.setdefault("DEBUG", "false")
    yield
