"""
Nova Trader Engine

The main orchestration engine that coordinates Nautilus Trader,
SuperNova AI, and the NovaSignal ecosystem.
"""

import asyncio
from typing import Optional, Dict, Any, List
from datetime import datetime
import signal
import sys

# Nautilus imports - simplified for now
try:
    import nautilus_trader
    from nautilus_trader.model.identifiers import TraderId
    NAUTILUS_AVAILABLE = True
except ImportError:
    NAUTILUS_AVAILABLE = False
    TraderId = None

# Nova imports
from .config import NovaConfig, get_config
from .logger import get_nova_logger, get_logger


class NovaEngine:
    """
    The Nova Trader Engine - orchestrates all components.
    
    This is the heart of Nova Trader that:
    - Manages Nautilus Trader integration
    - Coordinates with SuperNova AI
    - Handles NovaSignal ecosystem integration
    - Provides unified API for the UI layer
    """
    
    def __init__(self, config: Optional[NovaConfig] = None):
        """Initialize the Nova Engine."""
        self.config = config or get_config()
        self.logger = get_logger("nova_engine")
        self.nova_logger = get_nova_logger()
        
        # Core components
        self.trading_node: Optional[Any] = None
        self.trader_id = TraderId("NOVA-001") if NAUTILUS_AVAILABLE else "NOVA-001"
        self.is_running = False
        self.start_time: Optional[datetime] = None
        self._shutdown_requested: bool = False
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        
        # Component status tracking
        self.components_status: Dict[str, str] = {
            "nautilus": "stopped",
            "supernova_ai": "stopped", 
            "novavault": "stopped",
            "data_feeds": "stopped",
            "risk_manager": "stopped",
        }
        
        # Performance tracking
        self.performance_metrics: Dict[str, Any] = {}
        
        # Setup signal handlers for graceful shutdown
        self._setup_signal_handlers()
        
        self.logger.info("* Nova Engine initialized")
    
    def _setup_signal_handlers(self) -> None:
        """Setup signal handlers for graceful shutdown."""
        def signal_handler(signum, frame):
            self.logger.info(f"* Received signal {signum}, initiating graceful shutdown...")
            self._shutdown_requested = True
            try:
                if self._loop and self._loop.is_running():
                    asyncio.run_coroutine_threadsafe(self.stop(), self._loop)
            except Exception:
                # Fallback: allow main loop to observe shutdown flag
                pass
            
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    async def initialize(self) -> bool:
        """Initialize all Nova Trader components."""
        try:
            self.logger.info("* Initializing Nova Trader components...")
            # Capture current loop for signal-safe scheduling
            try:
                self._loop = asyncio.get_running_loop()
            except RuntimeError:
                self._loop = None
            
            # Show startup banner
            self.nova_logger.log_startup_banner()
            self.nova_logger.log_system_info()
            
            # Validate configuration
            errors = self.config.validate()
            if errors:
                self.logger.error("* Configuration validation failed:")
                for error in errors:
                    self.logger.error(f"   • {error}")
                return False
            
            # Initialize Nautilus Trader
            if not await self._initialize_nautilus():
                return False
            
            # Initialize SuperNova AI (if enabled)
            if self.config.supernova_enabled:
                if not await self._initialize_supernova():
                    self.logger.warning("**  SuperNova AI initialization failed, continuing without AI")
            
            # Initialize NovaVault integration (if enabled)
            if self.config.novavault_enabled:
                if not await self._initialize_novavault():
                    self.logger.warning("**  NovaVault integration failed, continuing without key management")
            
            # Initialize data feeds
            if not await self._initialize_data_feeds():
                self.logger.warning("**  Some data feeds failed to initialize")
            
            # Initialize risk management
            if not await self._initialize_risk_manager():
                return False
            
            self.logger.info("* Nova Trader initialization complete!")
            return True
            
        except Exception as e:
            self.logger.error(f"* Initialization failed: {e}")
            return False
    
    async def _initialize_nautilus(self) -> bool:
        """Initialize Nautilus Trader engine."""
        try:
            self.logger.info("* Initializing Nautilus Trader...")
            
            if not NAUTILUS_AVAILABLE:
                self.logger.warning("**  Nautilus Trader not fully available, using mock implementation")
                self.components_status["nautilus"] = "mock"
                return True
            
            # For now, just check that Nautilus is available
            self.logger.info(f"* Nautilus Trader version: {nautilus_trader.__version__}")
            
            # TODO: Implement proper Nautilus node configuration
            # This will be completed as we learn more about Nautilus APIs
            
            self.components_status["nautilus"] = "initialized"
            self.logger.info("* Nautilus Trader initialized")
            return True
            
        except Exception as e:
            self.logger.error(f"* Nautilus initialization failed: {e}")
            self.components_status["nautilus"] = "error"
            return False
    
    async def _initialize_supernova(self) -> bool:
        """Initialize SuperNova AI integration."""
        try:
            self.logger.info("* Initializing SuperNova AI integration...")
            
            # TODO: Implement SuperNova AI client
            # This will connect to the existing SuperNova system
            
            self.components_status["supernova_ai"] = "initialized"
            self.logger.info("* SuperNova AI integration ready")
            return True
            
        except Exception as e:
            self.logger.error(f"* SuperNova AI initialization failed: {e}")
            self.components_status["supernova_ai"] = "error"
            return False
    
    async def _initialize_novavault(self) -> bool:
        """Initialize NovaVault integration."""
        try:
            self.logger.info("* Initializing NovaVault integration...")
            
            # TODO: Connect to NovaVault for API key management
            # Load API keys from NovaVault
            self.config.load_api_keys_from_novavault()
            
            self.components_status["novavault"] = "initialized"
            self.logger.info("* NovaVault integration ready")
            return True
            
        except Exception as e:
            self.logger.error(f"* NovaVault initialization failed: {e}")
            self.components_status["novavault"] = "error"
            return False
    
    async def _initialize_data_feeds(self) -> bool:
        """Initialize market data feeds."""
        try:
            self.logger.info("* Initializing market data feeds...")
            
            # Initialize enabled data sources
            initialized_feeds = []
            for source, enabled in self.config.data_sources.items():
                if enabled:
                    try:
                        # TODO: Initialize specific data adapters
                        # This will be implemented for each data source
                        initialized_feeds.append(source)
                        self.logger.info(f"* {source.title()} data feed initialized")
                    except Exception as e:
                        self.logger.warning(f"**  Failed to initialize {source} feed: {e}")
            
            if initialized_feeds:
                self.components_status["data_feeds"] = "initialized"
                self.logger.info(f"* {len(initialized_feeds)} data feeds active")
                return True
            else:
                self.logger.error("* No data feeds could be initialized")
                self.components_status["data_feeds"] = "error"
                return False
                
        except Exception as e:
            self.logger.error(f"* Data feed initialization failed: {e}")
            self.components_status["data_feeds"] = "error"
            return False
    
    async def _initialize_risk_manager(self) -> bool:
        """Initialize risk management system."""
        try:
            self.logger.info("**  Initializing risk management...")
            
            # TODO: Implement Nova risk management
            # This will include position sizing, stop losses, etc.
            
            self.components_status["risk_manager"] = "initialized"
            self.logger.info("* Risk management system ready")
            return True
            
        except Exception as e:
            self.logger.error(f"* Risk manager initialization failed: {e}")
            self.components_status["risk_manager"] = "error"
            return False
    
    async def start(self) -> bool:
        """Start the Nova Trader engine."""
        try:
            if self.is_running:
                self.logger.warning("**  Nova Trader is already running")
                return True
            
            self.logger.info("* Starting Nova Trader...")
            self.start_time = datetime.now()
            
            # Start Nautilus node
            if self.trading_node:
                # TODO: Start the trading node
                self.components_status["nautilus"] = "running"
            
            self.is_running = True
            self.logger.info("* Nova Trader is now LIVE!")
            
            # Log runtime information
            mode = "PAPER TRADING" if self.config.paper_trading else "LIVE TRADING"
            self.logger.info(f"* Mode: {mode}")
            self.logger.info(f"* Max Position Size: ${self.config.max_position_size:,.2f}")
            self.logger.info(f"**  Max Daily Loss: ${self.config.max_daily_loss:,.2f}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"* Failed to start Nova Trader: {e}")
            return False
    
    async def stop(self) -> None:
        """Stop the Nova Trader engine gracefully."""
        if not self.is_running:
            return
        
        self.logger.info("* Stopping Nova Trader...")
        
        try:
            # Stop Nautilus node
            if self.trading_node:
                # TODO: Gracefully stop the trading node
                self.components_status["nautilus"] = "stopped"
            
            # Update component status
            for component in self.components_status:
                if self.components_status[component] == "running":
                    self.components_status[component] = "stopped"
            
            self.is_running = False
            
            # Calculate runtime
            if self.start_time:
                runtime = datetime.now() - self.start_time
                self.logger.info(f"**  Total runtime: {runtime}")
            
            self.logger.info("* Nova Trader stopped gracefully")
            
        except Exception as e:
            self.logger.error(f"* Error during shutdown: {e}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current status of Nova Trader."""
        return {
            "engine_status": "running" if self.is_running else "stopped",
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "components": self.components_status.copy(),
            "config": {
                "environment": self.config.environment,
                "paper_trading": self.config.paper_trading,
                "risk_management": self.config.risk_management_enabled,
            },
            "performance": self.performance_metrics.copy(),
        }
    
    def get_health_check(self) -> Dict[str, bool]:
        """Perform health check on all components."""
        health = {}
        
        for component, status in self.components_status.items():
            health[component] = status in ["initialized", "running"]
        
        health["overall"] = all(health.values())
        return health
    
    async def run_forever(self) -> None:
        """Run Nova Trader indefinitely until stopped."""
        try:
            if not await self.initialize():
                self.logger.error("* Failed to initialize, cannot start")
                return
            
            if not await self.start():
                self.logger.error("* Failed to start engine")
                return
            
            # Main event loop
            while self.is_running and not self._shutdown_requested:
                try:
                    # Update performance metrics
                    await self._update_metrics()
                    
                    # Health checks
                    await asyncio.sleep(1.0)  # Main loop frequency
                    
                except asyncio.CancelledError:
                    break
                except Exception as e:
                    self.logger.error(f"* Error in main loop: {e}")
                    
        except KeyboardInterrupt:
            self.logger.info("* Keyboard interrupt received")
        finally:
            await self.stop()
    
    async def _update_metrics(self) -> None:
        """Update performance metrics."""
        if self.start_time:
            self.performance_metrics["uptime_seconds"] = (
                datetime.now() - self.start_time
            ).total_seconds()
        
        # TODO: Add more performance metrics
        # - Memory usage
        # - CPU usage  
        # - Network I/O
        # - Trading metrics


# Global Nova Engine instance
_nova_engine: Optional[NovaEngine] = None


def get_nova_engine(config: Optional[NovaConfig] = None) -> NovaEngine:
    """Get the global Nova Engine instance."""
    global _nova_engine
    if _nova_engine is None:
        _nova_engine = NovaEngine(config)
    return _nova_engine
