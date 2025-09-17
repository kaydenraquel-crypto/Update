"""
NovaSignal NautilusTrader Backend

High-performance algorithmic trading engine built on NautilusTrader.
"""

__version__ = "0.1.0"

from .engine import NovaSignalEngine
from .config import NautilusConfig, get_nautilus_config

__all__ = [
    "NovaSignalEngine",
    "NautilusConfig", 
    "get_nautilus_config",
]
