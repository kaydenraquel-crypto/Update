"""
NautilusTrader client for SuperNova Bridge.
"""
import asyncio
import json
from typing import Dict, Any, Optional
import aioredis
import structlog

from .config import BridgeConfig


class NautilusClient:
    """Client for communicating with NautilusTrader engine."""
    
    def __init__(self, config: BridgeConfig, redis: aioredis.Redis):
        self.config = config
        self.redis = redis
        self.logger = structlog.get_logger(__name__)
        self.connected = False
        self.running = False
        
    async def start(self):
        """Start the Nautilus client."""
        self.running = True
        self.logger.info("Starting Nautilus client")
        
        # Start monitoring connection
        asyncio.create_task(self._connection_monitor())
        
        # Connect to NautilusTrader
        await self._connect()
        
        self.logger.info("Nautilus client started")
    
    async def stop(self):
        """Stop the Nautilus client."""
        self.running = False
        self.connected = False
        self.logger.info("Nautilus client stopped")
    
    async def _connect(self):
        """Connect to NautilusTrader engine."""
        try:
            # TODO: Implement actual connection to NautilusTrader
            # This would typically use WebSocket or gRPC connection
            self.connected = True
            self.logger.info("Connected to NautilusTrader", 
                           host=self.config.nautilus_host, 
                           port=self.config.nautilus_port)
        except Exception as e:
            self.logger.error("Failed to connect to NautilusTrader", error=str(e))
            self.connected = False
    
    async def _connection_monitor(self):
        """Monitor connection to NautilusTrader."""
        while self.running:
            if not self.connected:
                await self._connect()
            await asyncio.sleep(30)  # Check every 30 seconds
    
    async def send_signal(self, signal: Dict[str, Any]):
        """Send trading signal to NautilusTrader."""
        if not self.connected:
            self.logger.warning("Cannot send signal - not connected to NautilusTrader")
            return
        
        try:
            # TODO: Implement actual signal sending
            self.logger.info("Sending signal to NautilusTrader", signal=signal)
            
            # For now, just publish to Redis topic that NautilusTrader would monitor
            await self.redis.publish(self.config.nautilus_order_topic, json.dumps({
                "type": "agent_signal",
                "data": signal,
                "source": "supernova-bridge"
            }))
        
        except Exception as e:
            self.logger.error("Failed to send signal", error=str(e))
    
    def is_connected(self) -> bool:
        """Check if connected to NautilusTrader."""
        return self.connected
