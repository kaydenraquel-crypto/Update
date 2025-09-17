"""
SuperNova Bridge - Main service for connecting AI agents with NautilusTrader.
"""
import asyncio
import json
import logging
from typing import Dict, Any, List, Optional, Callable
from datetime import datetime
import aioredis
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import structlog
import uvicorn

from .config import BridgeConfig, get_bridge_config, get_redis_url, MessagePriority
from .message_router import MessageRouter
from .nautilus_client import NautilusClient
from .agent_coordinator import AgentCoordinator


class BridgeMessage(BaseModel):
    """Standard message format for the bridge."""
    id: str
    timestamp: datetime
    source: str
    target: str
    message_type: str
    priority: MessagePriority
    data: Dict[str, Any]
    metadata: Dict[str, Any] = {}


class WebSocketManager:
    """Manages WebSocket connections for real-time communication."""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.connection_metadata: Dict[WebSocket, Dict[str, Any]] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str, client_type: str):
        """Accept and track a new WebSocket connection."""
        await websocket.accept()
        self.active_connections.append(websocket)
        self.connection_metadata[websocket] = {
            "client_id": client_id,
            "client_type": client_type,
            "connected_at": datetime.now(),
            "subscriptions": set()
        }
    
    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            self.connection_metadata.pop(websocket, None)
    
    async def send_to_client(self, websocket: WebSocket, message: Dict[str, Any]):
        """Send message to a specific client."""
        try:
            await websocket.send_text(json.dumps(message))
        except Exception as e:
            logging.error(f"Failed to send message to client: {e}")
            self.disconnect(websocket)
    
    async def broadcast(self, message: Dict[str, Any], client_type: Optional[str] = None):
        """Broadcast message to all connected clients or specific client type."""
        disconnected = []
        for websocket in self.active_connections:
            metadata = self.connection_metadata.get(websocket, {})
            if client_type is None or metadata.get("client_type") == client_type:
                try:
                    await websocket.send_text(json.dumps(message))
                except:
                    disconnected.append(websocket)
        
        # Clean up disconnected clients
        for websocket in disconnected:
            self.disconnect(websocket)
    
    async def subscribe_client(self, websocket: WebSocket, topics: List[str]):
        """Subscribe client to specific topics."""
        if websocket in self.connection_metadata:
            self.connection_metadata[websocket]["subscriptions"].update(topics)


class SuperNovaBridge:
    """Main SuperNova Bridge service."""
    
    def __init__(self, config: BridgeConfig):
        self.config = config
        self.logger = structlog.get_logger(__name__)
        
        # Core components
        self.redis: Optional[aioredis.Redis] = None
        self.message_router: Optional[MessageRouter] = None
        self.nautilus_client: Optional[NautilusClient] = None
        self.agent_coordinator: Optional[AgentCoordinator] = None
        
        # FastAPI app
        self.app = FastAPI(title="SuperNova Bridge", version="0.1.0")\n        self.websocket_manager = WebSocketManager()\n        \n        # Message processing\n        self.message_handlers: Dict[str, Callable] = {}\n        self.message_queue = asyncio.Queue(maxsize=config.message_buffer_size)\n        self.running = False\n        \n        self._setup_routes()\n        self._setup_middleware()\n    \n    def _setup_routes(self):\n        \"\"\"Setup FastAPI routes.\"\"\"\n        \n        @self.app.get(\"/health\")\n        async def health_check():\n            \"\"\"Health check endpoint.\"\"\"\n            return {\n                \"status\": \"healthy\",\n                \"timestamp\": datetime.now().isoformat(),\n                \"service\": self.config.service_name,\n                \"redis_connected\": self.redis is not None,\n                \"active_connections\": len(self.websocket_manager.active_connections)\n            }\n        \n        @self.app.websocket(\"/ws/{client_type}/{client_id}\")\n        async def websocket_endpoint(websocket: WebSocket, client_type: str, client_id: str):\n            \"\"\"WebSocket endpoint for real-time communication.\"\"\"\n            await self.websocket_manager.connect(websocket, client_id, client_type)\n            try:\n                while True:\n                    data = await websocket.receive_text()\n                    message = json.loads(data)\n                    await self.handle_websocket_message(websocket, message)\n            except WebSocketDisconnect:\n                self.websocket_manager.disconnect(websocket)\n        \n        @self.app.post(\"/api/message\")\n        async def send_message(message: BridgeMessage):\n            \"\"\"Send message through the bridge.\"\"\"\n            try:\n                await self.route_message(message.dict())\n                return {\"status\": \"success\", \"message_id\": message.id}\n            except Exception as e:\n                raise HTTPException(status_code=500, detail=str(e))\n        \n        @self.app.get(\"/api/status\")\n        async def get_status():\n            \"\"\"Get bridge status and metrics.\"\"\"\n            return {\n                \"service\": self.config.service_name,\n                \"uptime\": \"00:00:00\",  # TODO: Calculate actual uptime\n                \"message_queue_size\": self.message_queue.qsize(),\n                \"active_connections\": len(self.websocket_manager.active_connections),\n                \"message_routes\": list(self.config.message_routes.keys()),\n                \"agents_connected\": 0,  # TODO: Get from agent coordinator\n                \"nautilus_connected\": self.nautilus_client.is_connected() if self.nautilus_client else False\n            }\n    \n    def _setup_middleware(self):\n        \"\"\"Setup FastAPI middleware.\"\"\"\n        self.app.add_middleware(\n            CORSMiddleware,\n            allow_origins=self.config.allowed_origins,\n            allow_credentials=True,\n            allow_methods=[\"*\"],\n            allow_headers=[\"*\"]\n        )\n    \n    async def start(self):\n        \"\"\"Start the bridge service.\"\"\"\n        try:\n            self.logger.info(\"Starting SuperNova Bridge\", service=self.config.service_name)\n            \n            # Connect to Redis\n            redis_url = get_redis_url(self.config)\n            self.redis = aioredis.from_url(redis_url)\n            await self.redis.ping()\n            self.logger.info(\"Connected to Redis\", url=redis_url)\n            \n            # Initialize components\n            self.message_router = MessageRouter(self.config, self.redis)\n            self.nautilus_client = NautilusClient(self.config, self.redis)\n            self.agent_coordinator = AgentCoordinator(self.config, self.redis)\n            \n            # Start components\n            await self.message_router.start()\n            await self.nautilus_client.start()\n            await self.agent_coordinator.start()\n            \n            # Start message processing loop\n            self.running = True\n            asyncio.create_task(self._message_processing_loop())\n            \n            # Setup message handlers\n            await self._setup_message_handlers()\n            \n            self.logger.info(\"SuperNova Bridge started successfully\")\n            \n        except Exception as e:\n            self.logger.error(\"Failed to start SuperNova Bridge\", error=str(e))\n            raise\n    \n    async def stop(self):\n        \"\"\"Stop the bridge service.\"\"\"\n        self.logger.info(\"Stopping SuperNova Bridge\")\n        self.running = False\n        \n        # Stop components\n        if self.agent_coordinator:\n            await self.agent_coordinator.stop()\n        if self.nautilus_client:\n            await self.nautilus_client.stop()\n        if self.message_router:\n            await self.message_router.stop()\n        \n        # Close Redis connection\n        if self.redis:\n            await self.redis.close()\n        \n        self.logger.info(\"SuperNova Bridge stopped\")\n    \n    async def _setup_message_handlers(self):\n        \"\"\"Setup message handlers for different message types.\"\"\"\n        # Market data handler\n        async def handle_market_data(message: Dict[str, Any]):\n            await self.websocket_manager.broadcast({\n                \"type\": \"market_data\",\n                \"data\": message\n            }, client_type=\"ui\")\n        \n        # Order event handler\n        async def handle_order_event(message: Dict[str, Any]):\n            await self.websocket_manager.broadcast({\n                \"type\": \"order_event\", \n                \"data\": message\n            })\n        \n        # Agent signal handler\n        async def handle_agent_signal(message: Dict[str, Any]):\n            # Route to NautilusTrader\n            if self.nautilus_client:\n                await self.nautilus_client.send_signal(message)\n        \n        self.message_handlers = {\n            \"market_data\": handle_market_data,\n            \"order_event\": handle_order_event,\n            \"agent_signal\": handle_agent_signal\n        }\n    \n    async def _message_processing_loop(self):\n        \"\"\"Main message processing loop.\"\"\"\n        while self.running:\n            try:\n                # Process queued messages\n                while not self.message_queue.empty():\n                    message = await self.message_queue.get()\n                    await self.process_message(message)\n                \n                await asyncio.sleep(0.1)  # Small delay to prevent high CPU usage\n                \n            except Exception as e:\n                self.logger.error(\"Error in message processing loop\", error=str(e))\n                await asyncio.sleep(1)\n    \n    async def process_message(self, message: Dict[str, Any]):\n        \"\"\"Process a single message.\"\"\"\n        try:\n            message_type = message.get(\"message_type\")\n            if message_type in self.message_handlers:\n                await self.message_handlers[message_type](message)\n            else:\n                self.logger.warning(\"Unknown message type\", message_type=message_type)\n        except Exception as e:\n            self.logger.error(\"Failed to process message\", error=str(e), message=message)\n    \n    async def route_message(self, message: Dict[str, Any]):\n        \"\"\"Route message through the system.\"\"\"\n        await self.message_queue.put(message)\n    \n    async def handle_websocket_message(self, websocket: WebSocket, message: Dict[str, Any]):\n        \"\"\"Handle incoming WebSocket message.\"\"\"\n        try:\n            message_type = message.get(\"type\")\n            \n            if message_type == \"subscribe\":\n                topics = message.get(\"topics\", [])\n                await self.websocket_manager.subscribe_client(websocket, topics)\n            elif message_type == \"agent_command\":\n                # Route to agent system\n                if self.agent_coordinator:\n                    await self.agent_coordinator.send_command(message.get(\"data\", {}))\n            else:\n                await self.route_message(message)\n                \n        except Exception as e:\n            self.logger.error(\"Failed to handle WebSocket message\", error=str(e))\n    \n    def run(self):\n        \"\"\"Run the bridge service.\"\"\"\n        uvicorn.run(\n            self.app,\n            host=self.config.service_host,\n            port=self.config.service_port,\n            log_level=self.config.log_level.lower()\n        )\n\n\nasync def main():\n    \"\"\"Main entry point.\"\"\"\n    config = get_bridge_config()\n    bridge = SuperNovaBridge(config)\n    \n    try:\n        await bridge.start()\n        # Keep running (in production this would be handled by uvicorn)\n        while True:\n            await asyncio.sleep(1)\n    except KeyboardInterrupt:\n        await bridge.stop()\n    except Exception as e:\n        logging.error(f\"Bridge failed: {e}\")\n        await bridge.stop()\n        raise\n\n\nif __name__ == \"__main__\":\n    asyncio.run(main())
