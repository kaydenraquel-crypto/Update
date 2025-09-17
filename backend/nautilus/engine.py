"""
Main NautilusTrader engine runner for NovaSignal trading system.
"""
import asyncio
import logging
from typing import Optional
from pathlib import Path

from nautilus_trader.config import TradingNodeConfig
from nautilus_trader.live.node import TradingNode
from nautilus_trader.model.identifiers import TraderId

from .config import get_nautilus_config


class NovaSignalEngine:
    """Main trading engine for NovaSignal system."""
    
    def __init__(self, config_override: Optional[dict] = None):
        """Initialize the NovaSignal engine."""
        self.config = get_nautilus_config()
        if config_override:
            self.config.update(config_override)
            
        self.node: Optional[TradingNode] = None
        self.logger = logging.getLogger(__name__)
        
    async def start(self) -> None:
        """Start the trading engine."""
        try:
            # Create trading node configuration
            node_config = TradingNodeConfig(
                trader_id=TraderId(self.config["engine"]["trader_id"]),
                **self.config
            )
            
            # Initialize the trading node
            self.node = TradingNode(config=node_config)
            
            # Add strategies here
            # self.node.trader.add_strategy(YourStrategy(config=strategy_config))
            
            # Start the engine
            await self.node.start_async()
            self.logger.info("NovaSignal trading engine started successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to start trading engine: {e}")
            raise
            
    async def stop(self) -> None:
        """Stop the trading engine."""
        if self.node:
            await self.node.stop_async()
            self.logger.info("NovaSignal trading engine stopped")
            
    async def run(self) -> None:
        """Run the engine until stopped."""
        try:
            await self.start()
            # Keep running until interrupted
            while True:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            self.logger.info("Received interrupt signal, shutting down...")
        finally:
            await self.stop()


async def main():
    """Main entry point."""
    engine = NovaSignalEngine()
    await engine.run()


if __name__ == "__main__":
    asyncio.run(main())
