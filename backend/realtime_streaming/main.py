"""
NovaSignal Real-Time Streaming System - Main Application
=======================================================

Ultra-high-performance real-time market data streaming system
with multi-source integration, advanced analytics, and sub-50ms latency.

Features:
- Multi-source data integration (Binance, Alpha Vantage, IEX Cloud, etc.)
- WebSocket connection pooling with room-based subscriptions
- Redis caching and InfluxDB time-series storage
- Real-time technical indicator calculations
- Advanced performance monitoring and optimization
- Automatic failover and redundancy
- Pattern recognition and alert system
"""

import asyncio
import logging
import os
import sys
import yaml
from pathlib import Path
from typing import Dict, Any
import uvicorn
from contextlib import asynccontextmanager

# Add current directory to Python path
sys.path.append(str(Path(__file__).parent))

from server import RealTimeStreamingService, app
from data_sources import DataSourceFactory, MultiSourceDataAggregator
from storage import StorageManager
from processors import RealTimeDataProcessor
from monitoring import monitoring_system

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global services
streaming_service = None
config = None

def load_config(config_path: str = "config.yaml") -> Dict[str, Any]:
    """Load configuration from YAML file"""
    try:
        config_file = Path(__file__).parent / config_path

        if not config_file.exists():
            logger.warning(f"Config file {config_path} not found, using defaults")
            return get_default_config()

        with open(config_file, 'r') as file:
            config_data = yaml.safe_load(file)

        # Expand environment variables
        config_data = expand_env_vars(config_data)

        logger.info("Configuration loaded successfully")
        return config_data

    except Exception as e:
        logger.error(f"Error loading configuration: {e}")
        return get_default_config()

def expand_env_vars(obj: Any) -> Any:
    """Recursively expand environment variables in configuration"""
    if isinstance(obj, dict):
        return {key: expand_env_vars(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [expand_env_vars(item) for item in obj]
    elif isinstance(obj, str) and obj.startswith("${") and obj.endswith("}"):
        env_var = obj[2:-1]
        return os.getenv(env_var, obj)
    else:
        return obj

def get_default_config() -> Dict[str, Any]:
    """Get default configuration"""
    return {
        "server": {
            "host": "0.0.0.0",
            "port": 8004,
            "debug": False,
            "log_level": "INFO"
        },
        "data_sources": {
            "binance": {"enabled": True},
            "yahoo_finance": {"enabled": True}
        },
        "redis": {
            "url": "redis://localhost:6379",
            "db": 0
        },
        "influxdb": {
            "url": "http://localhost:8086",
            "token": "",
            "org": "novacorp",
            "bucket": "market_data"
        },
        "monitoring": {
            "enabled": True
        }
    }

class NovaSignalStreamingApp:
    """Main application class"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.storage_manager = None
        self.data_processor = None
        self.data_sources = {}
        self.data_aggregator = None

    async def initialize(self):
        """Initialize all application components"""
        try:
            logger.info("🚀 Initializing NovaSignal Real-Time Streaming System...")

            # Initialize storage systems
            logger.info("📦 Initializing storage systems...")
            redis_config = self.config.get("redis", {})
            influx_config = self.config.get("influxdb", {})

            self.storage_manager = StorageManager(redis_config, influx_config)
            await self.storage_manager.initialize()

            # Initialize data processor
            logger.info("⚙️ Initializing data processor...")
            self.data_processor = RealTimeDataProcessor(self.storage_manager)

            # Initialize data sources
            logger.info("📡 Initializing data sources...")
            source_config = self.config.get("data_sources", {})
            self.data_sources = DataSourceFactory.create_data_sources(source_config)

            # Connect all data sources
            for name, source in self.data_sources.items():
                try:
                    await source.connect()
                    logger.info(f"✅ Connected to {name}")
                except Exception as e:
                    logger.error(f"❌ Failed to connect to {name}: {e}")

            # Initialize data aggregator
            self.data_aggregator = MultiSourceDataAggregator(self.data_sources)

            # Initialize monitoring system
            if self.config.get("monitoring", {}).get("enabled", True):
                logger.info("📊 Starting performance monitoring...")
                await monitoring_system.start()

                # Add alert callback
                monitoring_system.add_alert_callback(self._handle_performance_alert)

            # Setup data processor alert callback
            self.data_processor.add_alert_callback(self._handle_trading_alert)

            logger.info("✨ NovaSignal Real-Time Streaming System initialized successfully!")

        except Exception as e:
            logger.error(f"💥 Failed to initialize application: {e}")
            raise

    async def shutdown(self):
        """Shutdown all application components"""
        try:
            logger.info("🛑 Shutting down NovaSignal Real-Time Streaming System...")

            # Stop monitoring
            if monitoring_system.is_running:
                await monitoring_system.stop()

            # Disconnect data sources
            for name, source in self.data_sources.items():
                try:
                    await source.disconnect()
                    logger.info(f"📴 Disconnected from {name}")
                except Exception as e:
                    logger.error(f"Error disconnecting from {name}: {e}")

            # Shutdown storage
            if self.storage_manager:
                await self.storage_manager.shutdown()

            logger.info("✅ Shutdown completed")

        except Exception as e:
            logger.error(f"Error during shutdown: {e}")

    async def process_symbol_subscription(self, symbol: str, callback):
        """Handle symbol subscription from WebSocket clients"""
        try:
            logger.info(f"📈 Processing subscription for {symbol}")

            # Subscribe to data from best available source
            await self.data_aggregator.get_aggregated_data(symbol,
                lambda tick: self._handle_tick_data(symbol, tick, callback))

        except Exception as e:
            logger.error(f"Error processing subscription for {symbol}: {e}")

    async def _handle_tick_data(self, symbol: str, tick, callback):
        """Handle incoming tick data"""
        try:
            # Record performance metrics
            monitoring_system.record_message(100)  # Approximate message size

            # Process through data pipeline
            aggregated_data = await self.data_processor.process_tick(tick)

            # Send to WebSocket callback
            await callback(aggregated_data)

        except Exception as e:
            logger.error(f"Error handling tick data for {symbol}: {e}")
            monitoring_system.record_error()

    async def _handle_performance_alert(self, alert):
        """Handle performance alerts"""
        logger.warning(f"🚨 Performance Alert: {alert.message}")

        # Could integrate with external alerting systems here
        # (Slack, email, PagerDuty, etc.)

    async def _handle_trading_alert(self, alert):
        """Handle trading alerts"""
        logger.info(f"📊 Trading Alert: {alert.message}")

        # Could integrate with trading systems or notifications here

    def get_system_status(self):
        """Get comprehensive system status"""
        status = {
            "application": "NovaSignal Real-Time Streaming System",
            "version": "1.0.0",
            "status": "running",
            "uptime": "N/A",  # Would calculate actual uptime
            "data_sources": {},
            "storage": {},
            "monitoring": {}
        }

        # Data source status
        for name, source in self.data_sources.items():
            status["data_sources"][name] = source.get_health_status()

        # Storage status
        if self.storage_manager:
            status["storage"] = self.storage_manager.get_storage_stats()

        # Monitoring status
        if monitoring_system.is_running:
            status["monitoring"] = monitoring_system.get_system_status()

        return status

# Global application instance
nova_app = None

@asynccontextmanager
async def lifespan(app):
    """Application lifespan management"""
    global nova_app, config

    # Startup
    config = load_config()
    nova_app = NovaSignalStreamingApp(config)
    await nova_app.initialize()

    # Update the streaming service reference
    global streaming_service
    from server import streaming_service
    streaming_service.nova_app = nova_app

    yield

    # Shutdown
    if nova_app:
        await nova_app.shutdown()

# Update the FastAPI app with lifespan
app.router.lifespan_context = lifespan

# Add additional endpoints
@app.get("/system/status")
async def get_system_status():
    """Get comprehensive system status"""
    if nova_app:
        return nova_app.get_system_status()
    return {"status": "not_initialized"}

@app.get("/system/health")
async def get_system_health():
    """Get system health summary"""
    if nova_app:
        status = nova_app.get_system_status()

        # Calculate overall health score
        health_score = 100
        issues = []

        # Check data source health
        for name, source_status in status.get("data_sources", {}).items():
            if not source_status.get("connected", False):
                health_score -= 20
                issues.append(f"{name}_disconnected")

        # Check monitoring
        if not status.get("monitoring", {}).get("monitoring_active", False):
            health_score -= 10
            issues.append("monitoring_inactive")

        return {
            "health_score": max(health_score, 0),
            "status": "healthy" if health_score > 80 else "degraded" if health_score > 50 else "unhealthy",
            "issues": issues,
            "timestamp": "2024-01-01T00:00:00Z"  # Would use actual timestamp
        }

    return {"health_score": 0, "status": "not_initialized"}

@app.get("/system/metrics")
async def get_system_metrics():
    """Get real-time system metrics"""
    if nova_app and monitoring_system.is_running:
        return monitoring_system.get_system_status()
    return {"error": "Monitoring not available"}

if __name__ == "__main__":
    # Load configuration
    config = load_config()

    # Server configuration
    server_config = config.get("server", {})
    host = server_config.get("host", "0.0.0.0")
    port = server_config.get("port", 8004)
    debug = server_config.get("debug", False)
    log_level = server_config.get("log_level", "info").lower()

    # Print startup banner
    print("\n" + "="*80)
    print("🌟 NovaSignal Real-Time Streaming System 🌟")
    print("="*80)
    print("🚀 Ultra-high-performance market data streaming")
    print("⚡ Sub-50ms latency targeting")
    print("📊 Multi-source data aggregation")
    print("🔄 Redis caching & InfluxDB storage")
    print("📈 Real-time technical indicators")
    print("🎯 Advanced pattern recognition")
    print("📊 Performance monitoring & optimization")
    print("="*80)
    print(f"🌐 WebSocket: ws://{host}:{port}/ws/stream")
    print(f"📖 API Docs: http://{host}:{port}/docs")
    print(f"❤️ Health: http://{host}:{port}/system/health")
    print(f"📊 Status: http://{host}:{port}/system/status")
    print("="*80)
    print()

    # Configure uvicorn
    uvicorn_config = {
        "app": "main:app",
        "host": host,
        "port": port,
        "log_level": log_level,
        "access_log": True,
        "ws_ping_interval": 20,
        "ws_ping_timeout": 10,
        "lifespan": "on"
    }

    if debug:
        uvicorn_config.update({
            "reload": True,
            "reload_dirs": [str(Path(__file__).parent)]
        })

    # Start the server
    try:
        uvicorn.run(**uvicorn_config)
    except KeyboardInterrupt:
        print("\n🛑 Shutdown signal received")
    except Exception as e:
        logger.error(f"💥 Server startup failed: {e}")
        sys.exit(1)