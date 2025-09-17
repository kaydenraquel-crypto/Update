"""
Nova Trader Configuration Management

Handles configuration for Nova Trader including Nautilus integration,
SuperNova AI settings, and NovaSignal ecosystem connections.

Enhancements:
- Environment variable overrides (prefix: NOVA_TRADER_)
- Safer (de)serialization with unknown-key tolerance
- Centralized default config path discovery
"""

import os
from dataclasses import dataclass, field, asdict
from typing import Dict, Optional, Any, Mapping
from pathlib import Path
import json


@dataclass
class NovaConfig:
    """Nova Trader configuration settings."""
    
    # Core Settings
    app_name: str = "Nova Trader"
    version: str = "0.1.0"
    environment: str = "development"  # development, staging, production
    
    # Nautilus Integration
    nautilus_config_path: Optional[str] = None
    nautilus_log_level: str = "INFO"
    
    # SuperNova AI Integration
    supernova_enabled: bool = True
    supernova_api_url: str = "http://localhost:8000"
    supernova_model_path: Optional[str] = None
    
    # NovaSignal Ecosystem
    novavault_enabled: bool = True
    novavault_data_path: Optional[str] = None
    desktop_ui_integration: bool = True
    
    # Trading Settings
    paper_trading: bool = True
    live_trading: bool = False
    risk_management_enabled: bool = True
    max_position_size: float = 10000.0  # USD
    max_daily_loss: float = 1000.0  # USD
    
    # Data Sources
    data_sources: Dict[str, bool] = field(default_factory=lambda: {
        "polygon": False,
        "alpaca": False,
        "binance": False,
        "coinbase": False,
        "yahoo": True,  # Free data source enabled by default
    })
    
    # API Keys (loaded from NovaVault)
    api_keys: Dict[str, str] = field(default_factory=dict)
    
    # Performance Settings
    cache_enabled: bool = True
    cache_size_mb: int = 512
    max_concurrent_requests: int = 10
    
    # Logging
    log_level: str = "INFO"
    log_file_path: Optional[str] = None
    log_to_console: bool = True
    
    # UI Settings
    ui_theme: str = "dark"  # dark, light, nova
    ui_update_frequency_ms: int = 100
    chart_update_frequency_ms: int = 250
    
    @classmethod
    def default_config_path(cls) -> Path:
        """Return the default config file path, overridable via env.

        Env var: NOVA_TRADER_CONFIG_PATH
        Default: ~/.nova_trader/config/nova_trader.json
        """
        env_path = os.getenv("NOVA_TRADER_CONFIG_PATH")
        if env_path:
            return Path(env_path).expanduser()
        return Path.home() / ".nova_trader" / "config" / "nova_trader.json"

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "NovaConfig":
        """Create config from dict ignoring unknown keys."""
        allowed = {f.name for f in cls.__dataclass_fields__.values()}  # type: ignore[attr-defined]
        filtered = {k: v for k, v in dict(data).items() if k in allowed}
        return cls(**filtered)

    @classmethod
    def load_from_file(cls, config_path: str | Path) -> "NovaConfig":
        """Load configuration from JSON file, creating default if missing."""
        path = Path(config_path)
        if not path.exists():
            config = cls()
            config.save_to_file(path)
            return config

        with path.open('r', encoding='utf-8') as f:
            config_data = json.load(f)

        return cls.from_dict(config_data)
    
    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-serializable dict of the config."""
        raw = asdict(self)
        # Ensure only JSON-serializable primitives remain
        out: Dict[str, Any] = {}
        for k, v in raw.items():
            if isinstance(v, (str, int, float, bool, dict, list)) or v is None:
                out[k] = v
        return out

    def save_to_file(self, config_path: str | Path) -> None:
        """Save configuration to JSON file."""
        path = Path(config_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open('w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=2)
    
    def get_data_path(self) -> Path:
        """Get the data directory path."""
        data_path = Path.home() / ".nova_trader" / "data"
        data_path.mkdir(parents=True, exist_ok=True)
        return data_path
    
    def get_config_path(self) -> Path:
        """Get the configuration directory path."""
        config_path = Path.home() / ".nova_trader" / "config"
        config_path.mkdir(parents=True, exist_ok=True)
        return config_path
    
    def get_logs_path(self) -> Path:
        """Get the logs directory path."""
        logs_path = Path.home() / ".nova_trader" / "logs"
        logs_path.mkdir(parents=True, exist_ok=True)
        return logs_path
    
    def load_api_keys_from_novavault(self) -> None:
        """Load API keys from NovaVault if available."""
        # TODO: Implement NovaVault integration
        # This will be implemented when we integrate with the existing NovaVault
        pass
    
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment.lower() == "production"
    
    def is_live_trading_enabled(self) -> bool:
        """Check if live trading is safely enabled."""
        return (
            self.live_trading and 
            not self.paper_trading and 
            self.risk_management_enabled and
            self.is_production()
        )
    
    def validate(self) -> list[str]:
        """Validate configuration and return list of errors."""
        errors = []
        
        # Validate trading settings
        if self.live_trading and self.paper_trading:
            errors.append("Cannot enable both live trading and paper trading")
            
        if self.max_position_size <= 0:
            errors.append("Max position size must be positive")
            
        if self.max_daily_loss <= 0:
            errors.append("Max daily loss must be positive")
            
        # Validate data sources
        if not any(self.data_sources.values()):
            errors.append("At least one data source must be enabled")
            
        # Validate API settings
        if self.supernova_enabled and not self.supernova_api_url:
            errors.append("SuperNova API URL required when SuperNova is enabled")
            
        return errors

    def update_from_env(self, prefix: str = "NOVA_TRADER_") -> None:
        """Override config fields from environment variables.

        Coerces basic types (bool, int, float) when possible.
        Example: NOVA_TRADER_PAPER_TRADING=false
        """
        def coerce(val: str, current: Any) -> Any:
            if isinstance(current, bool):
                return val.strip().lower() in {"1", "true", "yes", "on"}
            if isinstance(current, int) and val.isdigit():
                try:
                    return int(val)
                except Exception:
                    return current
            if isinstance(current, float):
                try:
                    return float(val)
                except Exception:
                    return current
            if isinstance(current, dict):
                try:
                    parsed = json.loads(val)
                    return parsed if isinstance(parsed, dict) else current
                except Exception:
                    return current
            return val

        for field_name in self.__dataclass_fields__.keys():  # type: ignore[attr-defined]
            env_key = prefix + field_name.upper()
            if env_key in os.environ:
                current_val = getattr(self, field_name)
                setattr(self, field_name, coerce(os.environ[env_key], current_val))


# Global configuration instance
_config: Optional[NovaConfig] = None


def get_config() -> NovaConfig:
    """Get the global Nova Trader configuration."""
    global _config
    if _config is None:
        config_path = NovaConfig.default_config_path()
        _config = NovaConfig.load_from_file(config_path)
        # Environment overrides (if any)
        _config.update_from_env()
    return _config


def set_config(config: NovaConfig) -> None:
    """Set the global Nova Trader configuration."""
    global _config
    _config = config
