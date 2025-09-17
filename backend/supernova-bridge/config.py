"""
SuperNova Bridge configuration for connecting AI agents with NautilusTrader.
"""
import os
from typing import Dict, List, Any
from pydantic import BaseSettings, Field
from enum import Enum


class MessagePriority(Enum):
    """Message priority levels for the bridge."""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


class BridgeConfig(BaseSettings):
    """Configuration for SuperNova Bridge service."""
    
    # Service configuration
    service_name: str = "supernova-bridge"
    service_port: int = 8000
    service_host: str = "0.0.0.0"
    debug_mode: bool = False
    
    # Redis configuration for message bus
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 2  # Use different DB from NautilusTrader
    redis_password: str = None
    redis_ssl: bool = False
    
    # NautilusTrader integration
    nautilus_host: str = "localhost"
    nautilus_port: int = 7500
    nautilus_message_bus_topic: str = "nautilus.events"
    nautilus_order_topic: str = "nautilus.orders"
    nautilus_position_topic: str = "nautilus.positions"
    
    # Agent system integration
    agent_message_topic: str = "agents.messages"
    agent_status_topic: str = "agents.status"
    agent_commands_topic: str = "agents.commands"
    token_management_topic: str = "agents.tokens"
    
    # WebSocket configuration
    websocket_max_connections: int = 100
    websocket_heartbeat_interval: int = 30
    websocket_reconnect_attempts: int = 5
    
    # Message processing
    message_buffer_size: int = 10000
    message_batch_size: int = 100
    message_timeout_seconds: int = 30
    max_retry_attempts: int = 3
    
    # Performance monitoring
    metrics_enabled: bool = True
    metrics_port: int = 8001
    health_check_interval: int = 10
    
    # Logging
    log_level: str = "INFO"
    log_format: str = "structured"  # structured or plain
    log_file: str = None
    
    # Security
    api_key_required: bool = False
    allowed_origins: List[str] = ["*"]
    jwt_secret: str = "your-secret-key-here"
    
    # Trading configuration
    max_order_size: float = 1000000.0
    risk_check_enabled: bool = True
    dry_run_mode: bool = False  # For testing without real trades
    
    # Message routing configuration
    message_routes: Dict[str, Dict[str, Any]] = {
        "market_data": {
            "source": "nautilus.market_data",
            "targets": ["agents.market_data", "ui.market_data"],
            "priority": MessagePriority.NORMAL.value,
            "buffer_size": 1000
        },
        "order_events": {
            "source": "nautilus.orders",
            "targets": ["agents.orders", "ui.orders"],
            "priority": MessagePriority.HIGH.value,
            "buffer_size": 500
        },
        "position_updates": {
            "source": "nautilus.positions",
            "targets": ["agents.positions", "ui.positions"],
            "priority": MessagePriority.HIGH.value,
            "buffer_size": 500
        },
        "agent_signals": {
            "source": "agents.signals",
            "targets": ["nautilus.signals"],
            "priority": MessagePriority.CRITICAL.value,
            "buffer_size": 100
        },
        "agent_commands": {
            "source": "agents.commands",
            "targets": ["nautilus.commands"],
            "priority": MessagePriority.HIGH.value,
            "buffer_size": 200
        }
    }
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


def get_bridge_config() -> BridgeConfig:
    """Get SuperNova Bridge configuration."""
    return BridgeConfig()


def get_redis_url(config: BridgeConfig) -> str:
    """Build Redis connection URL from configuration."""
    scheme = "rediss" if config.redis_ssl else "redis"
    auth = f":{config.redis_password}@" if config.redis_password else ""
    return f"{scheme}://{auth}{config.redis_host}:{config.redis_port}/{config.redis_db}"
