"""
SuperNova Bridge - Connecting AI agents with NautilusTrader

High-performance bridge service for coordinating between the multi-agent system
and the NautilusTrader trading engine.
"""

__version__ = "0.1.0"

from .bridge import SuperNovaBridge, BridgeMessage
from .config import BridgeConfig, get_bridge_config
from .message_router import MessageRouter
from .nautilus_client import NautilusClient
from .agent_coordinator import AgentCoordinator

__all__ = [
    "SuperNovaBridge",
    "BridgeMessage", 
    "BridgeConfig",
    "get_bridge_config",
    "MessageRouter",
    "NautilusClient",
    "AgentCoordinator",
]
