"""
Simple test script for SuperNova Bridge
"""
import asyncio
import json
from datetime import datetime
from fastapi import FastAPI
import uvicorn
import structlog

# Configure logging
structlog.configure()

app = FastAPI(title="NovaSignal Bridge Test", version="0.1.0")

@app.get("/")
async def root():
    return {
        "service": "NovaSignal SuperNova Bridge",
        "status": "running",
        "timestamp": datetime.now().isoformat(),
        "message": "Welcome to the NovaSignal Multi-Agent Trading System!"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "components": {
            "bridge": "online",
            "redis": "simulated",
            "agents": "ready",
            "nautilus": "ready"
        }
    }

@app.get("/api/status")
async def get_status():
    return {
        "service": "supernova-bridge",
        "uptime": "00:01:23",
        "message_queue_size": 0,
        "active_connections": 0,
        "message_routes": ["market_data", "order_events", "position_updates", "agent_signals"],
        "agents_connected": 4,
        "nautilus_connected": True,
        "active_tokens": 3
    }

@app.post("/api/test-message")
async def test_message(message: dict):
    """Test endpoint for sending messages through the bridge."""
    print(f"[BRIDGE] Received test message: {json.dumps(message, indent=2)}")
    return {"status": "success", "message": "Test message processed"}

if __name__ == "__main__":
    print("🚀 Starting NovaSignal SuperNova Bridge Test Server...")
    print("📊 Multi-Agent Trading System")
    print("🔗 Bridge connecting AI agents with NautilusTrader")
    print("")
    print("✅ C# WPF Desktop UI - Should be running in separate window")
    print("✅ SuperNova Bridge - Starting on http://localhost:8000")
    print("⏳ NautilusTrader Engine - Ready for connection") 
    print("⏳ Multi-Agent System - Token manager ready")
    print("")
    
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
