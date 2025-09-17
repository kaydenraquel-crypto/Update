"""
Message routing component for SuperNova Bridge.
"""
import asyncio
import json
from typing import Dict, Any, List
import aioredis
import structlog

from .config import BridgeConfig


class MessageRouter:
    """Routes messages between different components of the system."""
    
    def __init__(self, config: BridgeConfig, redis: aioredis.Redis):
        self.config = config
        self.redis = redis
        self.logger = structlog.get_logger(__name__)
        self.running = False
        self.subscribers: Dict[str, asyncio.Task] = {}
    
    async def start(self):
        """Start the message router."""
        self.running = True
        self.logger.info("Starting message router")
        
        # Start subscribers for each message route
        for route_name, route_config in self.config.message_routes.items():
            source = route_config["source"]
            task = asyncio.create_task(self._subscribe_to_topic(source, route_config))
            self.subscribers[route_name] = task
        
        self.logger.info("Message router started", routes=len(self.subscribers))
    
    async def stop(self):
        """Stop the message router."""
        self.running = False
        self.logger.info("Stopping message router")
        
        # Cancel all subscriber tasks
        for task in self.subscribers.values():
            task.cancel()
        
        # Wait for tasks to complete
        await asyncio.gather(*self.subscribers.values(), return_exceptions=True)
        self.subscribers.clear()
        
        self.logger.info("Message router stopped")
    
    async def _subscribe_to_topic(self, topic: str, route_config: Dict[str, Any]):
        """Subscribe to a Redis topic and route messages."""
        pubsub = self.redis.pubsub()
        try:
            await pubsub.subscribe(topic)
            self.logger.info("Subscribed to topic", topic=topic)
            
            while self.running:
                try:
                    message = await pubsub.get_message(timeout=1.0)
                    if message and message["type"] == "message":
                        await self._route_message(message["data"], route_config)
                except asyncio.TimeoutError:
                    continue
                except Exception as e:
                    self.logger.error("Error processing message", topic=topic, error=str(e))
                    await asyncio.sleep(1)
        
        finally:
            await pubsub.unsubscribe(topic)
            await pubsub.close()
    
    async def _route_message(self, message_data: bytes, route_config: Dict[str, Any]):
        """Route a message to its targets."""
        try:
            # Decode message
            message = json.loads(message_data.decode())
            
            # Route to each target
            targets = route_config["targets"]
            for target in targets:
                await self._send_to_target(target, message)
        
        except Exception as e:
            self.logger.error("Failed to route message", error=str(e))
    
    async def _send_to_target(self, target: str, message: Dict[str, Any]):
        """Send message to a specific target."""
        try:
            # Add routing metadata
            routed_message = {
                "original_message": message,
                "routed_by": "supernova-bridge",
                "target": target,
                "timestamp": asyncio.get_event_loop().time()
            }
            
            # Publish to target topic
            await self.redis.publish(target, json.dumps(routed_message))
        
        except Exception as e:
            self.logger.error("Failed to send to target", target=target, error=str(e))
    
    async def publish_message(self, topic: str, message: Dict[str, Any]):
        """Publish a message to a topic."""
        try:
            await self.redis.publish(topic, json.dumps(message))
        except Exception as e:
            self.logger.error("Failed to publish message", topic=topic, error=str(e))
