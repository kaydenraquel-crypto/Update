"""
NautilusTrader configuration for NovaSignal trading system.
"""
import os
from typing import Dict, Any
from pathlib import Path
from pydantic import BaseSettings


class NautilusConfig(BaseSettings):
    """Configuration settings for NautilusTrader engine."""
    
    # Redis configuration
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: str = None
    
    # PostgreSQL configuration
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "nautilus"
    postgres_user: str = "nautilus"
    postgres_password: str = "password"
    
    # Engine configuration
    engine_environment: str = "backtest"  # backtest, sandbox, live
    logging_level: str = "INFO"
    log_to_file: bool = True
    
    # Data configuration
    data_catalog_path: str = "data/catalog"
    cache_enabled: bool = True
    
    # Risk management
    max_order_size: float = 100000.0
    max_notional_per_order: float = 1000000.0
    max_position_size: float = 500000.0
    
    # Venue configurations
    venues: Dict[str, Dict[str, Any]] = {
        "BINANCE": {
            "adapter": "BinanceSpotDataClient",
            "api_key": "${BINANCE_API_KEY}",
            "api_secret": "${BINANCE_API_SECRET}",
            "base_url_http": None,
            "base_url_ws": None,
            "us": False,
        },
        "INTERACTIVE_BROKERS": {
            "adapter": "InteractiveBrokersClient", 
            "host": "127.0.0.1",
            "port": 7497,
            "client_id": 1,
        }
    }
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


def get_nautilus_config() -> Dict[str, Any]:
    """Get NautilusTrader engine configuration dictionary."""
    config = NautilusConfig()
    
    return {
        "engine": {
            "environment": config.engine_environment,
            "trader_id": "NOVA-001",
            "machine_id": "NOVA-DESKTOP",
            "instance_id": "001",
        },
        "message_bus": {
            "database": {
                "type": "redis",
                "host": config.redis_host,
                "port": config.redis_port,
                "db": config.redis_db,
                "password": config.redis_password,
            }
        },
        "cache": {
            "database": {
                "type": "redis",
                "host": config.redis_host,
                "port": config.redis_port,
                "db": config.redis_db + 1,  # Use different DB for cache
                "password": config.redis_password,
            }
        },
        "data_engine": {
            "qsize": 100000,
            "use_previous_close": True,
        },
        "risk_engine": {
            "qsize": 10000,
            "max_order_size": config.max_order_size,
            "max_notional_per_order": config.max_notional_per_order,
        },
        "exec_engine": {
            "qsize": 10000,
            "allow_cash_positions": True,
        },
        "logging": {
            "log_level": config.logging_level,
            "log_to_file": config.log_to_file,
            "log_file_format": "{time} | {level} | {name} | {message}",
        },
        "venues": config.venues,
    }
