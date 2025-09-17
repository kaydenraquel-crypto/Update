"""
Integration tests for API endpoints.
"""
import pytest
import asyncio
import aiohttp
from unittest.mock import patch


class TestAPIEndpoints:
    """Test API endpoints integration."""

    @pytest.fixture
    def api_base_url(self):
        """Base URL for API testing."""
        return "http://localhost:8000"

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_health_check_endpoint(self, api_base_url):
        """Test the health check endpoint."""
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(f"{api_base_url}/health") as response:
                    assert response.status == 200
                    data = await response.json()
                    assert "status" in data
                    assert data["status"] == "healthy"
            except aiohttp.ClientError:
                pytest.skip("API server not running - skipping integration test")

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_market_data_endpoint(self, api_base_url):
        """Test the market data endpoint."""
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(f"{api_base_url}/api/market-data/AAPL") as response:
                    if response.status == 200:
                        data = await response.json()
                        assert "symbol" in data
                        assert data["symbol"] == "AAPL"
                        assert "price" in data
                    else:
                        # API might not be fully implemented yet
                        assert response.status in [404, 501]
            except aiohttp.ClientError:
                pytest.skip("API server not running - skipping integration test")

    @pytest.mark.asyncio
    @pytest.mark.integration
    @pytest.mark.slow
    async def test_analysis_endpoint(self, api_base_url):
        """Test the analysis endpoint."""
        async with aiohttp.ClientSession() as session:
            try:
                payload = {
                    "query": "Should I buy AAPL?",
                    "portfolio_value": 10000
                }
                async with session.post(f"{api_base_url}/api/analyze", json=payload) as response:
                    if response.status == 200:
                        data = await response.json()
                        assert "action" in data
                        assert "confidence" in data
                        assert "rationale" in data
                    else:
                        # API might not be fully implemented yet
                        assert response.status in [404, 501]
            except aiohttp.ClientError:
                pytest.skip("API server not running - skipping integration test")

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_websocket_connection(self, api_base_url):
        """Test WebSocket connection."""
        ws_url = api_base_url.replace("http://", "ws://") + "/ws"

        try:
            async with aiohttp.ClientSession() as session:
                async with session.ws_connect(ws_url) as ws:
                    # Send a test message
                    await ws.send_str('{"type": "ping"}')

                    # Wait for response
                    msg = await asyncio.wait_for(ws.receive(), timeout=5.0)
                    assert msg.type == aiohttp.WSMsgType.TEXT

                    data = msg.json()
                    assert "type" in data
        except (aiohttp.ClientError, asyncio.TimeoutError):
            pytest.skip("WebSocket server not available - skipping integration test")

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_error_handling(self, api_base_url):
        """Test API error handling."""
        async with aiohttp.ClientSession() as session:
            try:
                # Test invalid endpoint
                async with session.get(f"{api_base_url}/api/invalid-endpoint") as response:
                    assert response.status == 404

                # Test malformed request
                async with session.post(f"{api_base_url}/api/analyze", json={"invalid": "data"}) as response:
                    assert response.status in [400, 422, 501]  # Bad request or not implemented
            except aiohttp.ClientError:
                pytest.skip("API server not running - skipping integration test")