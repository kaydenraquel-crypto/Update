"""
Agent coordinator for SuperNova Bridge.
"""
import asyncio
import json
from typing import Dict, Any, List
import aioredis
import structlog

from .config import BridgeConfig


class AgentCoordinator:
    """Coordinates communication with the multi-agent system."""
    
    def __init__(self, config: BridgeConfig, redis: aioredis.Redis):
        self.config = config
        self.redis = redis
        self.logger = structlog.get_logger(__name__)
        self.running = False
        self.connected_agents: Dict[str, Dict[str, Any]] = {}
        
    async def start(self):
        """Start the agent coordinator."""
        self.running = True
        self.logger.info("Starting agent coordinator")
        
        # Start agent status monitoring
        asyncio.create_task(self._monitor_agent_status())
        
        # Start token management monitoring
        asyncio.create_task(self._monitor_token_management())
        
        self.logger.info("Agent coordinator started")
    
    async def stop(self):
        """Stop the agent coordinator."""
        self.running = False
        self.logger.info("Agent coordinator stopped")
    
    async def _monitor_agent_status(self):
        """Monitor agent status updates."""
        pubsub = self.redis.pubsub()
        try:
            await pubsub.subscribe(self.config.agent_status_topic)
            
            while self.running:
                try:
                    message = await pubsub.get_message(timeout=1.0)
                    if message and message["type"] == "message":
                        await self._handle_agent_status(message["data"])
                except asyncio.TimeoutError:
                    continue
                except Exception as e:
                    self.logger.error("Error monitoring agent status", error=str(e))
                    await asyncio.sleep(1)
        finally:
            await pubsub.unsubscribe(self.config.agent_status_topic)
            await pubsub.close()
    
    async def _monitor_token_management(self):
        """Monitor token management events."""
        pubsub = self.redis.pubsub()
        try:
            await pubsub.subscribe(self.config.token_management_topic)
            
            while self.running:
                try:
                    message = await pubsub.get_message(timeout=1.0)
                    if message and message["type"] == "message":
                        await self._handle_token_event(message["data"])
                except asyncio.TimeoutError:
                    continue
                except Exception as e:
                    self.logger.error("Error monitoring token events", error=str(e))
                    await asyncio.sleep(1)
        finally:
            await pubsub.unsubscribe(self.config.token_management_topic)
            await pubsub.close()
    
    async def _handle_agent_status(self, message_data: bytes):
        """Handle agent status update."""
        try:
            status_update = json.loads(message_data.decode())
            agent_id = status_update.get("agent_id")
            
            if agent_id:
                self.connected_agents[agent_id] = {
                    "status": status_update.get("status"),
                    "last_seen": asyncio.get_event_loop().time(),
                    "capabilities": status_update.get("capabilities", []),
                    "current_task": status_update.get("current_task")
                }
                
                self.logger.info("Agent status updated", 
                               agent_id=agent_id, 
                               status=status_update.get("status"))
        
        except Exception as e:
            self.logger.error("Failed to handle agent status", error=str(e))
    
    async def _handle_token_event(self, message_data: bytes):
        """Handle token management event."""
        try:
            token_event = json.loads(message_data.decode())
            
            self.logger.info("Token event received", 
                           event=token_event.get("event"),
                           file=token_event.get("file"),
                           agent=token_event.get("agent"))
        
        except Exception as e:
            self.logger.error("Failed to handle token event", error=str(e))
    
    async def send_command(self, command: Dict[str, Any]):
        """Send command to agent system."""
        try:
            await self.redis.publish(self.config.agent_commands_topic, json.dumps({
                "type": "command",
                "data": command,
                "source": "supernova-bridge",
                "timestamp": asyncio.get_event_loop().time()
            }))
            
            self.logger.info("Command sent to agents", command=command)
        
        except Exception as e:
            self.logger.error("Failed to send command to agents", error=str(e))
    
    def get_agent_count(self) -> int:
        """Get number of connected agents."""
        # Clean up old agents (not seen in last 60 seconds)
        current_time = asyncio.get_event_loop().time()
        active_agents = {
            agent_id: info for agent_id, info in self.connected_agents.items()
            if current_time - info["last_seen"] < 60
        }
        self.connected_agents = active_agents
        return len(active_agents)
