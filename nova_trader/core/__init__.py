"""
Nova Trader Core Module

The heart of Nova Trader - built on Nautilus Trader foundation
with SuperNova AI integration and custom Nova enhancements.
"""

__version__ = "0.1.0"
__author__ = "NovaSignal Team"

from .engine import NovaEngine
from .config import NovaConfig
from .logger import NovaLogger, get_nova_logger

__all__ = [
    "NovaEngine",
    "NovaConfig", 
    "NovaLogger",
    "get_nova_logger",
]