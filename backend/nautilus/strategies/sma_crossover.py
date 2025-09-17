"""
SMA Crossover Strategy (Scaffold)
---------------------------------

This module contains a minimal configuration holder for an SMA Crossover
strategy intended to be used with NautilusTrader. The actual Nautilus strategy
class should subclass the appropriate base strategy from NautilusTrader and
register indicators, signals, and orders. Since Nautilus API evolves and the
environment may vary, this scaffold ensures the configuration and intentions
are explicit without breaking runtime when Nautilus is absent.

Recommended parameters:
- fast_length: 20
- slow_length: 50

Usage idea (pseudo-code):

    from nautilus_trader.core.nautilus import Strategy  # Example import
    class NautilusSMACrossover(Strategy):
        def __init__(self, fast_length=20, slow_length=50, **kwargs):
            super().__init__(**kwargs)
            # register indicators and crossover logic
            # place orders on crossover events

This scaffold is non-executable without implementing the full Nautilus strategy,
but provides a stable place for parameters and future integration.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SMACrossoverConfig:
    symbol: str
    fast_length: int = 20
    slow_length: int = 50
    timeframe: str = "1d"


__all__ = ["SMACrossoverConfig"]

