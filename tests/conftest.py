"""
Pytest configuration and shared fixtures for NovaSignal test suite.
"""
import os
import sys
import pytest
import asyncio
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Test environment setup
os.environ["TESTING"] = "true"
os.environ["LOG_LEVEL"] = "DEBUG"


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def test_env():
    """Provide test environment variables."""
    return {
        "TESTING": "true",
        "LOG_LEVEL": "DEBUG",
        "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY", "test-key"),
        "ANTHROPIC_API_KEY": os.getenv("ANTHROPIC_API_KEY", "test-key"),
    }


@pytest.fixture
def mock_portfolio():
    """Provide a mock portfolio for testing."""
    return {
        "value": 10000.0,
        "cash": 5000.0,
        "positions": {
            "AAPL": {"shares": 10, "price": 150.0},
            "GOOGL": {"shares": 5, "price": 100.0},
        }
    }


@pytest.fixture
def sample_market_data():
    """Provide sample market data for testing."""
    return {
        "symbol": "AAPL",
        "price": 150.25,
        "change": 2.50,
        "change_percent": 1.69,
        "volume": 1000000,
        "high": 152.00,
        "low": 148.50,
        "timestamp": "2025-09-15T10:00:00Z"
    }


@pytest.fixture(autouse=True)
def cleanup_after_test():
    """Clean up after each test."""
    yield
    # Cleanup code here if needed
    pass


# Pytest configuration
def pytest_configure(config):
    """Configure pytest."""
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
    config.addinivalue_line(
        "markers", "api: mark test as API test"
    )
    config.addinivalue_line(
        "markers", "ui: mark test as UI test"
    )


def pytest_collection_modifyitems(config, items):
    """Modify test collection."""
    # Add markers automatically based on test location
    for item in items:
        if "unit" in str(item.fspath):
            item.add_marker(pytest.mark.unit)
        elif "integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        elif "api" in str(item.fspath):
            item.add_marker(pytest.mark.api)
        elif "ui" in str(item.fspath):
            item.add_marker(pytest.mark.ui)